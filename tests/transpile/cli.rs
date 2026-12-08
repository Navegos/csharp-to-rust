use std::process::Command;

#[test]
fn cli_transpiles_add_example() {
    let manifest = std::path::PathBuf::from(env!("CARGO_MANIFEST_DIR"));
    let output = Command::new(env!("CARGO_BIN_EXE_cs2rs"))
        .arg(manifest.join("examples/add.cs"))
        .output()
        .expect("failed to run cs2rs");

    assert!(
        output.status.success(),
        "cs2rs failed: {}",
        String::from_utf8_lossy(&output.stderr)
    );
    let stdout = String::from_utf8(output.stdout).expect("stdout is valid UTF-8");
    assert_eq!(stdout, super::ADD);
}
