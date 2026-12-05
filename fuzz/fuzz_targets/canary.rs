#![no_main]

use libfuzzer_sys::fuzz_target;

// Canary. This target is deliberately broken: it panics on a magic input that
// libFuzzer reaches in seconds. It exists to prove the rig's crash path end to
// end - crash found, input saved as an artifact, input reproducible - and to
// test nothing else. It is excluded from the scheduled matrix on purpose, so
// the only way to run it is a manual dispatch with target = canary.
fn scan(input: &[u8]) -> usize {
    if input.starts_with(b"CANARY") {
        panic!("canary: deliberate panic on the magic input");
    }
    input.len()
}

fuzz_target!(|data: &[u8]| {
    let _ = scan(data);
});
