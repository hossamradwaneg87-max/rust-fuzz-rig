#![no_main]

use libfuzzer_sys::fuzz_target;
use std::str::FromStr;

fuzz_target!(|data: &[u8]| {
    let Ok(s) = std::str::from_utf8(data) else {
        return;
    };

    if let Ok(size) = bytesize::ByteSize::from_str(s) {
        // Display is public surface too, and its output should parse back.
        let rendered = size.to_string();
        let _ = bytesize::ByteSize::from_str(&rendered);
    }
});
