# sdc_loader.tcl: the sign-off flow's SDC reader.
#
# The SDC is evaluated command by command in a Tcl safe interpreter. The safe interpreter has no exec, open,
# source, file, socket, load, cd, exit, env or standard output. Only an allow list of SDC commands is aliased in,
# each through a checker that accepts only that command's allowed options, and object handles only when one of
# the aliased getters returned them. A command that fails or is refused is recorded and skipped.

namespace eval sdcg {
  variable out ""
  variable handles [dict create]
  variable errors {}
  variable ncmd 0
  variable safe ""
  # command -> {keys-with-a-value flags}; "-group" may repeat
  variable spec [dict create \
    create_clock            {{-name -period -waveform -comment} {-add}} \
    create_generated_clock  {{-name -source -master_clock -divide_by -multiply_by -duty_cycle -edges -edge_shift -comment} {-invert -combinational -add}} \
    set_clock_groups        {{-name -comment -group} {-logically_exclusive -physically_exclusive -asynchronous -allow_paths}} \
    set_clock_uncertainty   {{-from -rise_from -fall_from -to -rise_to -fall_to} {-rise -fall -setup -hold}} \
    set_clock_latency       {{-clock} {-source -rise -fall -min -max -early -late}} \
    set_clock_transition    {{} {-rise -fall -min -max}} \
    set_propagated_clock    {{} {}} \
    set_input_delay         {{-clock -reference_pin} {-rise -fall -max -min -clock_fall -add_delay -source_latency_included -network_latency_included}} \
    set_output_delay        {{-clock -reference_pin} {-rise -fall -max -min -clock_fall -add_delay -source_latency_included -network_latency_included}} \
    set_false_path          {{-from -rise_from -fall_from -through -rise_through -fall_through -to -rise_to -fall_to -comment} {-setup -hold -rise -fall -reset_path}} \
    set_multicycle_path     {{-from -rise_from -fall_from -through -rise_through -fall_through -to -rise_to -fall_to -comment} {-setup -hold -rise -fall -start -end -reset_path}} \
    set_max_delay           {{-from -rise_from -fall_from -through -rise_through -fall_through -to -rise_to -fall_to -comment} {-rise -fall -ignore_clock_latency -reset_path -datapath_only}} \
    set_min_delay           {{-from -rise_from -fall_from -through -rise_through -fall_through -to -rise_to -fall_to -comment} {-rise -fall -ignore_clock_latency -reset_path}} \
    set_case_analysis       {{} {}} \
    set_driving_cell        {{-lib_cell -library -pin -from_pin -input_transition_rise -input_transition_fall -multiply_by} {-rise -fall -min -max -dont_scale -no_design_rule}} \
    set_input_transition    {{} {-rise -fall -min -max}} \
    set_load                {{} {-rise -fall -max -min -subtract_pin_load -pin_load -wire_load}} \
    set_units               {{-time -capacitance -resistance -voltage -current -power -distance} {}} \
    set_max_transition      {{} {-clock_path -data_path -rise -fall}} \
    set_max_capacitance     {{} {}} \
    set_max_fanout          {{} {}} \
    group_path              {{-name -weight -from -through -to -comment} {-default}} \
    current_design          {{} {}} \
    get_ports               {{-of_objects} {-regexp -nocase -quiet}} \
    get_pins                {{-hsc -of_objects} {-hierarchical -regexp -nocase -quiet}} \
    get_cells               {{-hsc -of_objects} {-hierarchical -regexp -nocase -quiet}} \
    get_nets                {{-hsc -of_objects} {-hierarchical -regexp -nocase -quiet}} \
    get_clocks              {{} {-regexp -nocase -quiet}} \
    get_lib_cells           {{} {-regexp -nocase -quiet}} \
    all_inputs              {{} {-no_clocks}} \
    all_outputs             {{} {}} \
    all_clocks              {{} {}} \
    all_registers           {{-clock -rise_clock -fall_clock} {-cells -data_pins -clock_pins -async_pins -output_pins -level_sensitive -edge_triggered}} \
  ]
  variable getters {get_ports get_pins get_cells get_nets get_clocks get_lib_cells all_inputs all_outputs all_clocks all_registers}
}

proc sdcg::js {s} {
  set s [string map {\\ \\\\ \" \\\" \n \\n \r \\r \t \\t} $s]
  regsub -all {[\x00-\x1f]} $s {?} s
  return "\"$s\""
}
proc sdcg::num {x} { if {[string is double -strict $x]} { return [format %.6f $x] }; return null }
proc sdcg::emit {line} { variable out; puts $out $line; flush $out }

# Option check: every word that looks like an option must be one this command allows (a unique prefix is
# accepted, as OpenSTA does). Negative numbers are values, not options.
proc sdcg::check_args {cmd args} {
  variable spec
  variable handles
  lassign [dict get $spec $cmd] keys flags
  set all [concat $keys $flags]
  set norm {}
  set i 0
  set n [llength $args]
  while {$i < $n} {
    set a [lindex $args $i]
    if {[regexp {^-[A-Za-z_]} $a]} {
      set hits [lsearch -all -inline -glob $all "$a*"]
      if {[lsearch -exact $all $a] >= 0} { set hits [list $a] }
      if {[llength $hits] != 1} { error "$cmd: option $a is not accepted by the sign-off flow" }
      set opt [lindex $hits 0]
      lappend norm $opt
      if {[lsearch -exact $keys $opt] >= 0} {
        incr i
        if {$i >= $n} { error "$cmd: $opt needs a value" }
        set v [lindex $args $i]
        sdcg::check_value $cmd $v
        lappend norm $v
      }
    } else {
      sdcg::check_value $cmd $a
      lappend norm $a
    }
    incr i
  }
  return $norm
}

# A value may be a name, a pattern, a number or a list of them. A string shaped like an OpenSTA object handle is
# accepted only when an allowed getter returned it.
proc sdcg::check_value {cmd v} {
  variable handles
  if {[catch {llength $v}]} { error "$cmd: malformed list argument" }
  foreach w $v {
    if {[regexp {^_[0-9a-f]+_p_[A-Za-z]+$} $w] && ![dict exists $handles $w]} {
      error "$cmd: object $w was not returned by a get_* command"
    }
  }
}

proc sdcg::call {cmd args} {
  variable handles
  variable getters
  set norm [sdcg::check_args $cmd {*}$args]
  if {$cmd eq "current_design"} { return "" }
  if {$cmd eq "set_max_delay" && [lsearch -exact $norm -datapath_only] >= 0} {
    # Vivado's -datapath_only: max delay without clock latency, and no hold check on the same paths.
    set i [lsearch -exact $norm -datapath_only]
    set norm [lreplace $norm $i $i -ignore_clock_latency]
    set r [::set_max_delay {*}$norm]
    set fp {-hold}
    foreach k {-from -rise_from -fall_from -through -rise_through -fall_through -to -rise_to -fall_to} {
      set j [lsearch -exact $norm $k]
      if {$j >= 0} { lappend fp $k [lindex $norm [expr {$j + 1}]] }
    }
    ::set_false_path {*}$fp
    return $r
  }
  set r [::$cmd {*}$norm]
  if {[lsearch -exact $getters $cmd] >= 0} {
    foreach o $r { dict set handles $o 1 }
  }
  return $r
}

proc sdcg::make_safe {} {
  variable safe
  variable spec
  set safe [interp create -safe]
  foreach c {interp zlib chan vwait update after time timerate coroutine yield yieldto tailcall trace fcopy fileevent gets read seek tell eof flush fblocked close} {
    catch {$safe eval [list rename $c {}]}
  }
  foreach c [dict keys $spec] { interp alias $safe $c {} sdcg::call $c }
  $safe limit command -value 200000
}

# Load the SDC at path, command by command. Records every refused or failing command.
proc sdcg::load {path} {
  variable safe
  variable errors
  variable ncmd
  sdcg::make_safe
  set f [::open $path r]
  fconfigure $f -encoding utf-8 -profile replace
  set text [::read $f]
  ::close $f
  set cmd ""
  set start 0
  set ln 0
  foreach line [split $text "\n"] {
    incr ln
    if {$cmd eq ""} {
      if {[string trim $line] eq "" || [string index [string trimleft $line] 0] eq "#"} { continue }
      set start $ln
      set cmd $line
    } else {
      append cmd "\n" $line
    }
    if {[info complete $cmd] && ![regexp {\\$} $cmd]} {
      incr ncmd
      if {[catch {$safe eval $cmd} e]} {
        lappend errors [list $start [string range [string trim $cmd] 0 160] [string range $e 0 200]]
      }
      set cmd ""
    }
  }
  if {$cmd ne ""} { lappend errors [list $start [string range [string trim $cmd] 0 160] "incomplete command at end of file"] }
  set items {}
  foreach e $errors {
    lappend items "\[[lindex $e 0],[sdcg::js [lindex $e 1]],[sdcg::js [lindex $e 2]]\]"
  }
  sdcg::emit "{\"kind\":\"load\",\"commands\":$ncmd,\"errors\":\[[join $items ,]\]}"
  interp delete $safe
}

