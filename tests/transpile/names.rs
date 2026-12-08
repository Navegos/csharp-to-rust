#[test]
fn resolves_case_sensitive_names_before_mangling() {
    let method = csharp_to_rust::transpile_method(
        r#"
        public class Example {
            public static int Bind(int Value, int value, int value_2, int _) {
                {
                    int VALUE = 3;
                    return Value * 1000 + value * 100 + value_2 * 10 + VALUE + _;
                }
            }
        }
        "#,
    )
    .unwrap();
    let names: Vec<_> = method
        .parameters
        .iter()
        .map(|param| param.name.as_str())
        .collect();
    assert_eq!(names, ["value", "value_2", "value_2_2", "_value"]);
    super::assert_runs(
        "name_collisions",
        &method.rust_source,
        "assert_eq!(bind(7, 2, 4, 5), 7248);",
    );
}

#[test]
fn rejects_unknown_and_duplicate_source_names() {
    for (method, message) in [
        (
            "public static int Read(int Value) { return value; }",
            "unknown name 'value'",
        ),
        (
            "public static int Read(int Value, int Value) { return Value; }",
            "already declared",
        ),
        (
            "public static int Read(int Value) { { int Value = 1; return Value; } }",
            "already declared",
        ),
        (
            "public static int Read() { { int value = 1; } int value = 2; return value; }",
            "already declared",
        ),
        (
            "public static int Read(bool flag) { if (flag) { int value = 1; } return value; }",
            "unknown name 'value'",
        ),
    ] {
        let error = super::transpile(&format!("public class Example {{ {method} }}")).unwrap_err();
        assert!(error.contains(message), "{method}: {error}");
    }
}
