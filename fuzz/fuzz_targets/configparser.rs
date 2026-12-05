#![no_main]

use libfuzzer_sys::fuzz_target;

fuzz_target!(|data: &[u8]| {
    let Ok(s) = std::str::from_utf8(data) else {
        return;
    };

    let mut ini = configparser::ini::Ini::new();
    if ini.read(s.to_owned()).is_ok() {
        let _ = ini.sections();
        let _ = ini.writes();
    }

    // Case-sensitive parsing walks a different branch of the same code.
    let mut cs = configparser::ini::Ini::new_cs();
    let _ = cs.read(s.to_owned());
});
