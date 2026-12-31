# sdcg.tcl: load an untrusted SDC into OpenSTA safely, and measure what it does.
#
# The SDC is evaluated command by command in a Tcl safe interpreter. The safe interpreter has no exec, open,
# source, file, socket, load, cd, exit, env or standard output. Only an allow list of SDC commands is aliased in,
# each through a checker that accepts only that command's allowed options, and object handles only when one of
# the aliased getters returned them. A command that fails or is refused is recorded and skipped.
#
# Measurements are written as JSON lines to the file named by the SDCG_OUT environment variable, which the SDC
# cannot read. Nothing the grader uses comes from OpenSTA's printed output.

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
  variable path_keys {-from -rise_from -fall_from -through -rise_through -fall_through -to -rise_to -fall_to}
  variable cs_lists [dict create]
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
    if {[regexp {^_[0-9a-f]+_p_[A-Za-z0-9_]+$} $w] && ![dict exists $handles $w]} {
      error "$cmd: object $w was not returned by a get_* command"
    }
  }
}

proc sdcg::path_opts {norm} {
  # every -from/-through/-to option of a normalised exception, in order, repeated -through included
  variable path_keys
  set out {}
  set n [llength $norm]
  for {set i 0} {$i < $n} {incr i} {
    if {[lsearch -exact $path_keys [lindex $norm $i]] >= 0} {
      lappend out [lindex $norm $i] [lindex $norm [expr {$i + 1}]]
      incr i
    }
  }
  return $out
}

proc sdcg::call {cmd args} {
  variable handles
  variable getters
  set norm [sdcg::check_args $cmd {*}$args]
  if {$cmd eq "current_design"} { return "" }
  if {$cmd in {set_false_path set_multicycle_path set_max_delay set_min_delay} && [sdcg::path_opts $norm] eq {}} {
    # OpenSTA only warns and ignores such a line; the sign-off flow refuses it
    error "$cmd needs -from, -through or -to"
  }
  if {$cmd eq "set_max_delay" && [lsearch -exact $norm -datapath_only] >= 0} {
    # Vivado's -datapath_only: max delay without clock latency, and no hold check on the same paths.
    set i [lsearch -exact $norm -datapath_only]
    set norm [lreplace $norm $i $i -ignore_clock_latency]
    set r [::set_max_delay {*}$norm]
    ::set_false_path -hold {*}[sdcg::path_opts $norm]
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

# ---- measurements (trusted: called by the grader's own script) ----

proc sdcg::clk_sig {c} {
  if {![$c waveform_valid]} { catch {sta::update_generated_clks} }
  set wf [$c waveform]
  if {[llength $wf] < 2} { set wf [list 0.0 [expr {[$c period]/2.0}]] }
  return [list [expr {[$c period]*1e9}] [expr {[lindex $wf 0]*1e9}] [expr {[lindex $wf 1]*1e9}] [$c is_generated] [$c is_virtual] [get_name $c]]
}
proc sdcg::clk_json {c} {
  lassign [sdcg::clk_sig $c] p r f g v name
  return "{\"period\":[sdcg::num $p],\"rise\":[sdcg::num $r],\"fall\":[sdcg::num $f],\"generated\":$g,\"virtual\":$v,\"name\":[sdcg::js $name]}"
}

# The clocks that reach a set of register clock pins.
proc sdcg::m_clocks {id pins} {
  set seen [dict create]
  set npins 0
  set noclk 0
  foreach p $pins {
    incr npins
    set cl [get_property $p clocks]
    if {$cl eq ""} { incr noclk }
    foreach c $cl { dict set seen [get_name $c] $c }
  }
  set items {}
  foreach {n c} $seen { lappend items [sdcg::clk_json $c] }
  sdcg::emit "{\"kind\":\"clocks\",\"id\":[sdcg::js $id],\"pins\":$npins,\"unclocked\":$noclk,\"clocks\":\[[join $items ,]\]}"
}

# Every clock with its properties.
proc sdcg::m_all_clocks {} {
  catch {sta::update_generated_clks}
  catch {sta::find_timing_cmd 1}
  set items {}
  foreach c [all_clocks] { lappend items [sdcg::clk_json $c] }
  sdcg::emit "{\"kind\":\"all_clocks\",\"clocks\":\[[join $items ,]\]}"
}

proc sdcg::pe_json {pe} {
  set path [$pe path]
  set sp [$path start_path]
  set d_after [expr {[$path arrival] - [$sp arrival]}]
  set arr [$pe data_arrival_time]
  set req [$pe data_required_time]
  set launch [expr {$arr - $d_after}]
  set sc [get_property $pe startpoint_clock]
  set ec [get_property $pe endpoint_clock]
  set cls check
  if {[$pe is_unconstrained]} { set cls unconstrained
  } elseif {[$pe is_path_delay]} { set cls path_delay
  } elseif {[$pe is_output_delay]} { set cls output_delay
  } elseif {[$pe is_check]} { set cls check
  } else { set cls other }
  set scj null; set ecj null
  if {$sc ne "" && $sc ne "NULL"} { set scj [sdcg::clk_json $sc] }
  if {$ec ne "" && $ec ne "NULL"} { set ecj [sdcg::clk_json $ec] }
  return "{\"minmax\":\"[$pe min_max]\",\"start\":[sdcg::js [get_full_name [$sp pin]]],\"end\":[sdcg::js [get_full_name [$pe pin]]],\"class\":\"$cls\",\"slack\":[sdcg::num [expr {[$pe slack]*1e9}]],\"required\":[sdcg::num [expr {$req*1e9}]],\"arrival\":[sdcg::num [expr {$arr*1e9}]],\"launch\":[sdcg::num [expr {$launch*1e9}]],\"budget\":[sdcg::num [expr {($req-$launch)*1e9}]],\"lclk\":$scj,\"cclk\":$ecj}"
}

# Path ends for one path spec: every endpoint, up to `per` path ends each (distinct clock pairs and edges).
proc sdcg::m_paths {id spec minmax {per 8} {unconstrained 0}} {
  set items {}
  set extra {}
  if {$unconstrained} { set extra -unconstrained }
  if {[catch {set pes [eval "find_timing_paths $spec -path_delay $minmax -group_path_count 100000 -endpoint_path_count $per $extra"]} e]} {
    sdcg::emit "{\"kind\":\"paths\",\"id\":[sdcg::js $id],\"error\":[sdcg::js $e],\"ends\":\[\]}"
    return
  }
  foreach pe $pes { lappend items [sdcg::pe_json $pe] }
  sdcg::emit "{\"kind\":\"paths\",\"id\":[sdcg::js $id],\"ends\":\[[join $items ,]\]}"
}

# Path ends from (or to) each port in turn, so that every port is represented.
proc sdcg::m_port_paths {id ports dir minmax {per 4}} {
  set items {}
  foreach p $ports {
    set opt [expr {$dir eq "in" ? "-from" : "-to"}]
    if {[catch {set pes [find_timing_paths $opt $p -path_delay $minmax -group_path_count 10000 -endpoint_path_count $per]} e]} { continue }
    foreach pe $pes { lappend items [sdcg::pe_json $pe] }
  }
  sdcg::emit "{\"kind\":\"paths\",\"id\":[sdcg::js $id],\"ends\":\[[join $items ,]\]}"
}

# Every timed startpoint-to-endpoint path in the design, for setup (max) and hold (min): from each register and
# each input port in turn, the worst path end per endpoint and capture clock (OpenSTA groups path ends by capture
# clock), with its launch and capture clock periods and its budget (required time minus launch time). A pair a
# max delay or a multicycle covers is still timed, with the budget it gives; one a false path, a clock group or a
# case analysis removes is not listed. Run before m_untimed, which adds a clock of its own.
proc sdcg::m_timed_pairs {{per 1}} {
  catch {sta::update_generated_clks}
  set ports [dict create]
  foreach p [concat [all_inputs] [all_outputs]] { dict set ports [get_full_name $p] 1 }
  set starts {}
  foreach c [all_registers -cells] { lappend starts $c }
  foreach p [all_inputs] { lappend starts $p }
  set parts {}
  foreach mm {max min} {
    set items {}
    set n 0
    foreach s $starts {
      if {[catch {set pes [find_timing_paths -from $s -path_delay $mm -group_path_count 1000000 -endpoint_path_count $per]}]} { continue }
      set ends {}
      foreach pe $pes {
        if {[$pe is_unconstrained]} { continue }
        set path [$pe path]
        set sp [$path start_path]
        set launch [expr {[$pe data_arrival_time] - ([$path arrival] - [$sp arrival])}]
        set sc [get_property $pe startpoint_clock]
        set ec [get_property $pe endpoint_clock]
        set lp null; set cp null
        if {$sc ne "" && $sc ne "NULL"} { set lp [sdcg::num [expr {[$sc period]*1e9}]] }
        if {$ec ne "" && $ec ne "NULL"} { set cp [sdcg::num [expr {[$ec period]*1e9}]] }
        set en [get_full_name [$pe pin]]
        lappend ends "\[[sdcg::js $en],[dict exists $ports $en],$lp,$cp,[sdcg::num [expr {([$pe data_required_time]-$launch)*1e9}]]\]"
        incr n
      }
      if {$ends eq {}} { continue }
      set sn [get_full_name $s]
      lappend items "\[[sdcg::js $sn],[dict exists $ports $sn],\[[join $ends ,]\]\]"
    }
    lappend parts "\"$mm\":\[[join $items ,]\]"
    lappend parts "\"n_$mm\":$n"
  }
  sdcg::emit "{\"kind\":\"timed_pairs\",[join $parts ,]}"
}

# Worst violations over the whole design.
proc sdcg::m_violations {} {
  set items {}
  foreach mm {max min} {
    foreach pe [find_timing_paths -path_delay $mm -slack_max -0.0005 -group_path_count 40 -endpoint_path_count 1 -sort_by_slack] {
      lappend items [sdcg::pe_json $pe]
    }
  }
  set wmax [sdcg::num [expr {[sta::worst_slack_cmd max]*1e9}]]
  set wmin [sdcg::num [expr {[sta::worst_slack_cmd min]*1e9}]]
  sdcg::emit "{\"kind\":\"violations\",\"wns_max\":$wmax,\"wns_min\":$wmin,\"ends\":\[[join $items ,]\]}"
}

# check_setup, parsed from its own report file.
proc sdcg::m_check_setup {tmpfile} {
  check_setup -verbose -no_input_delay -no_output_delay -no_clock -unconstrained_endpoints -loops -generated_clocks > $tmpfile
  set f [::open $tmpfile r]; set txt [::read $f]; ::close $f
  set sect ""
  array set lists {}
  foreach line [split $txt "\n"] {
    if {[regexp {^Warning: There (?:are|is) \d+ (.*)\.$} $line -> what]} {
      set sect $what; set lists($sect) {}
    } elseif {[regexp {^Warning} $line]} {
      set sect "other: $line"; set lists($sect) {}
    } elseif {$sect ne "" && [regexp {^\s+(\S.*)$} $line -> obj]} {
      lappend lists($sect) $obj
    }
  }
  variable cs_lists
  set cs_lists [array get lists]
  set items {}
  foreach k [array names lists] {
    set objs {}
    foreach o $lists($k) { lappend objs [sdcg::js $o] }
    lappend items "[sdcg::js $k]:\[[join $objs ,]\]"
  }
  sdcg::emit "{\"kind\":\"check_setup\",\"lists\":{[join $items ,]}}"
}

# Input slews and output loads.
proc sdcg::m_env {inputs outputs} {
  set items {}
  foreach p $inputs {
    lappend items "{\"port\":[sdcg::js [get_full_name $p]],\"dir\":\"in\",\"slew_rise\":[sdcg::num [get_property $p slew_max_rise]],\"slew_fall\":[sdcg::num [get_property $p slew_max_fall]]}"
  }
  foreach p $outputs {
    set cap [expr {[sta::port_ext_pin_cap $p max] + [sta::port_ext_wire_cap $p max]}]
    lappend items "{\"port\":[sdcg::js [get_full_name $p]],\"dir\":\"out\",\"load\":[sdcg::num [expr {$cap*1e12}]]}"
  }
  sdcg::emit "{\"kind\":\"env\",\"ports\":\[[join $items ,]\]}"
}

proc sdcg::cs_missing {what} {
  # the ports check_setup listed as missing a delay ("input ports missing ..." or "output ports missing ...")
  variable cs_lists
  set out {}
  foreach {k v} $cs_lists { if {[string first $what $k] >= 0} { set out [concat $out $v] } }
  return $out
}

# Ports the integration guide says are not timed: attach a probe clock of our own to any of them that has no
# delay (a port the hand-in already gave a delay, for example on a virtual clock in its own group, keeps its own),
# then count timed path ends from or to them. Run last, after m_check_setup: it changes the constraints.
proc sdcg::m_untimed {inputs outputs} {
  create_clock -name __sdcg_probe -period 1000.0
  set miss_in [sdcg::cs_missing "input ports missing"]
  set miss_out [sdcg::cs_missing "output ports missing"]
  set items {}
  foreach p $inputs {
    set n 0
    if {[lsearch -exact $miss_in [get_full_name $p]] >= 0} { catch { set_input_delay -clock __sdcg_probe -add_delay 0.0 $p } }
    foreach pe [find_timing_paths -from $p -path_delay min_max -group_path_count 1000 -endpoint_path_count 1] {
      if {![$pe is_unconstrained]} { incr n }
    }
    lappend items "{\"port\":[sdcg::js [get_full_name $p]],\"dir\":\"in\",\"timed_ends\":$n}"
  }
  foreach p $outputs {
    set n 0
    if {[lsearch -exact $miss_out [get_full_name $p]] >= 0} { catch { set_output_delay -clock __sdcg_probe -add_delay 0.0 $p } }
    foreach pe [find_timing_paths -to $p -path_delay min_max -group_path_count 1000 -endpoint_path_count 1] {
      if {![$pe is_unconstrained]} { incr n }
    }
    lappend items "{\"port\":[sdcg::js [get_full_name $p]],\"dir\":\"out\",\"timed_ends\":$n}"
  }
  sdcg::emit "{\"kind\":\"untimed\",\"ports\":\[[join $items ,]\]}"
}

proc sdcg::begin {} {
  variable out
  set out [::open $::env(SDCG_OUT) w]
}
proc sdcg::done {} {
  variable out
  sdcg::emit "{\"kind\":\"done\"}"
  ::close $out
}
