#![no_main]

use libfuzzer_sys::fuzz_target;
use std::collections::BTreeMap;

fuzz_target!(|data: &[u8]| {
    let Ok(s) = std::str::from_utf8(data) else {
        return;
    };

    // Untyped target: the deserializer decides what each value is.
    let _ = serde_qs::from_str::<serde_json::Value>(s);

    // Typed targets, so the map and sequence paths get exercised too.
    let _ = serde_qs::from_str::<BTreeMap<String, String>>(s);
    let _ = serde_qs::from_str::<BTreeMap<String, Vec<String>>>(s);

    // Depth and parameter limits, which are the guard rails for hostile input.
    let _ = serde_qs::Config::new(5, 100).deserialize_str::<serde_json::Value>(s);
});
