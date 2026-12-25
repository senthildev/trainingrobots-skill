# Stage 4: Firmware

1. **Choose the vendor-supported stack** (ESP-IDF, nRF Connect SDK/Zephyr, STM32Cube). Pin the SDK version. Arduino is fine for a proof of concept; decide deliberately before production.
2. **Bring-up first**, one small test per block, in this order: power rails measured by the user, programming, clock and serial log, each sensor/bus, radio, sleep current. Give the user the expected reading and what a wrong one implies. Use a current-limited supply on first power-up.
3. **Generate pins from the shared pin map**, not from memory, in a single board header.
4. **Structure**: board support, drivers, application state machine, communications, storage. Keep logic testable on the computer without hardware.
5. **Production needs, easily forgotten**
   - Watchdog, brown-out behaviour, safe state after a crash
   - Signed updates with rollback; power loss during update must be survivable
   - Unique per-device identity and credentials. No shared default passwords
   - Secure boot, flash encryption and debug lock where the threat justifies them. These can be irreversible fuses: never burn them without the user's explicit go-ahead on that unit
   - Factory test mode reporting pass/fail and serial number
   - Version string visible to user and support
6. **Privacy**: list what data is collected, where it goes, how long it is kept, how to delete it. Marketing and packaging must match this list.
7. **Verify** on hardware: sleep and active current, reconnect after network loss, full battery to empty, update interrupted halfway, 72-hour soak. Log real results in test-plan.csv. Building successfully is not testing.

Mobile app: Flutter or native, with the pairing and update flow designed alongside firmware. The first five minutes of setup drive reviews and returns.
