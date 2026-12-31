1. Call nrf_modem_lib_init() before anything is sent to the modem.
2. Read a line from the console and pass it to the modem with nrf_modem_at_cmd.
3. Print the whole response: the information lines as well as the final OK or ERROR.
