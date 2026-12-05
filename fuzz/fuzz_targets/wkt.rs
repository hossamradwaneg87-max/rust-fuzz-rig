#![no_main]

use libfuzzer_sys::fuzz_target;
use std::str::FromStr;

fuzz_target!(|data: &[u8]| {
    let Ok(s) = std::str::from_utf8(data) else {
        return;
    };

    let _ = wkt::Wkt::<f64>::from_str(s);
    let _ = wkt::Wkt::<f32>::from_str(s);
});
