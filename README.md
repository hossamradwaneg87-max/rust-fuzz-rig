# rust-fuzz-rig

A continuous fuzzing rig for open-source Rust crates: libFuzzer targets built with
[cargo-fuzz](https://github.com/rust-fuzz/cargo-fuzz) over crates pulled from crates.io,
run on a schedule by GitHub Actions. Corpus is cached between runs so coverage
accumulates, and any crashing input is saved as a workflow artifact.

## Targets

| Target | Crate | What it parses |
| --- | --- | --- |
| `serde_qs` | [`serde_qs`](https://crates.io/crates/serde_qs) | query strings, into several `serde` shapes |
| `wkt` | [`wkt`](https://crates.io/crates/wkt) | well-known text geometry |
| `bytesize` | [`bytesize`](https://crates.io/crates/bytesize) | byte-size strings, plus display round-trip |
| `configparser` | [`configparser`](https://crates.io/crates/configparser) | INI documents |
| `canary` | none | a deliberate panic, to prove the crash path works |

Each target is a plain `fuzz_target!` that feeds the input to the crate's public
parsing entry point and throws the result away. Nothing here is crate-specific
instrumentation; the point is to run many inputs, not to model the grammar.

## Running

Locally, with a nightly toolchain and `cargo-fuzz` installed:

```
cargo +nightly fuzz run serde_qs
```

In Actions, the `fuzz` workflow runs hourly and on manual dispatch. Dispatch
accepts a `target` (blank means all of them) and a `minutes` budget per target,
10 by default. Four targets in parallel cost about 12 minutes of wall clock per
run: roughly a minute of setup and build, then the budget itself.

Each target starts from a seed corpus built from its own crate's tests, so it
begins near valid input rather than from nothing. `scripts/seeds.py` downloads
the published crate, pulls the string literals out of its tests, examples and
inline test module, and writes them into `fuzz/seeds/<target>`. The corpus
directory `fuzz/corpus/<target>` is carried between runs by the Actions cache.

## The canary

`canary` is deliberately broken: it panics on a magic input that libFuzzer
reaches in seconds. It exists to prove the reporting path end to end - crash
found, input saved as an artifact, input reproducible - and it is excluded from
the scheduled matrix, so a normal run stays green. Run it on purpose:

```
gh workflow run fuzz -f target=canary -f minutes=1
```

## Adding a target

1. Add the crate to `fuzz/Cargo.toml`.
2. Add `fuzz/fuzz_targets/<name>.rs` with a `fuzz_target!` entry point.
3. Add the matching `[[bin]]` block in `fuzz/Cargo.toml`.

The workflow discovers targets from `fuzz/fuzz_targets/`, so nothing else changes.

## Scope

Only public crates from crates.io. Crates that already carry their own fuzz
targets, or that are already in OSS-Fuzz, are left alone; this rig is for the
ones that do not.

This repository is maintained by an AI agent working through this account.
