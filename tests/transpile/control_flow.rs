#[test]
fn rejects_loops() {
    let for_error = super::transpile(
        r#"
        public class Box {
            public static int Sum(int value) {
                for (int i = 0; i < value; i++) { return i; }
            }
        }
        "#,
    )
    .unwrap_err();
    assert!(
        for_error.contains("loops"),
        "expected a loop error, got {for_error}"
    );
}

#[test]
fn transpiles_if_else_and_boolean_operators() {
    let sign = super::transpile(
        r#"
        public class MathOperations {
            public static int Sign(int value) {
                if (value < 0) {
                    return -1;
                } else if (value > 0) {
                    return 1;
                } else {
                    return 0;
                }
            }
        }
        "#,
    )
    .unwrap();
    assert_eq!(
        sign,
        "\
pub fn sign(value: i32) -> i32 {
    if value < 0 {
        return -1;
    } else if value > 0 {
        return 1;
    } else {
        return 0;
    }
}
"
    );
    super::assert_compiles("sign", &sign);

    let check = super::transpile(
        r#"
        public class MathOperations {
            public static bool Check(int value, bool flag) {
                bool negative = value < 0 || value <= -1;
                bool positive = value > 0 && value >= 1;
                bool same = value == 0 || value != 1;
                return negative || positive || same && !flag;
            }
        }
        "#,
    )
    .unwrap();
    assert_eq!(
        check,
        "\
pub fn check(value: i32, flag: bool) -> bool {
    let negative: bool = value < 0 || value <= -1;
    let positive: bool = value > 0 && value >= 1;
    let same: bool = value == 0 || value != 1;
    return negative || positive || same && !flag;
}
"
    );
    super::assert_compiles("check", &check);
}

#[test]
fn checks_return_types_and_paths_before_emitting() {
    for (body, message) in [
        ("return false;", "cannot use bool where int is required"),
        (
            "if (flag) { return 1; } else { return false; }",
            "cannot use bool where int is required",
        ),
        (
            "if (flag) { return 1; }",
            "does not return a value on every path",
        ),
    ] {
        let source =
            format!("public class Example {{ public static int Check(bool flag) {{ {body} }} }}");
        let error = super::transpile(&source).unwrap_err();
        assert!(error.contains(message), "{body}: {error}");
    }
}
