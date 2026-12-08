#[test]
fn library_example_uses_question_mark() -> Result<(), Box<dyn std::error::Error>> {
    let csharp = r#"
        public static class Calculator {
            public static int Add(int a, int b) {
                return a + b;
            }
        }
    "#;

    let rust = csharp_to_rust::transpile(csharp)?;
    assert_eq!(
        rust,
        "pub fn add(a: i32, b: i32) -> i32 {\n    i32::wrapping_add(a, b)\n}\n"
    );
    Ok(())
}

#[test]
fn transpiles_expression_bodied_method() {
    let source = r#"
        public class Math
        {
            [GpuKernel]
            public static int Add(int a, int b) => a + b;
        }
    "#;
    assert_eq!(
        super::transpile(source).unwrap(),
        "pub fn add(a: i32, b: i32) -> i32 {\n    i32::wrapping_add(a, b)\n}\n"
    );

    let mismatch = super::transpile(
        r#"
        public class Box {
            public static int Id(float value) => value;
        }
        "#,
    )
    .unwrap_err();
    assert!(
        mismatch.contains("cannot use float where int is required"),
        "expected a type error, got {mismatch}"
    );
}

#[test]
fn rejects_invalid_syntax() {
    let error = super::transpile(
        r#"
        public class Box {
            public static int Broken(int value) { return value + ; }
        }
        "#,
    )
    .unwrap_err();
    assert!(
        error.contains("syntax error"),
        "expected a syntax error, got {error}"
    );
}

#[test]
fn rejects_unsupported_type_and_multiple_methods() {
    let type_error = super::transpile(
        r#"
        public class Box {
            public static string Name(string value) { return value; }
        }
        "#,
    )
    .unwrap_err();
    assert!(
        type_error.contains("unsupported type 'string'"),
        "expected a type error, got {type_error}"
    );

    let count_error = super::transpile(
        r#"
        public class Box {
            public static int A(int value) { return value; }
            public static int B(int value) { return value; }
        }
        "#,
    )
    .unwrap_err();
    assert!(
        count_error.contains("expected exactly one method, found 2"),
        "expected a multiple-method error, got {count_error}"
    );
}

#[test]
fn rejects_unsupported_constructs() {
    let call = super::transpile(
        r#"
        public class Box {
            public static int Call(int value) { return Abs(value); }
        }
        "#,
    )
    .unwrap_err();
    assert!(
        call.contains("method calls"),
        "expected a method-call error, got {call}"
    );

    let array = super::transpile(
        r#"
        public class Box {
            public static int First(int[] value) { return 1; }
        }
        "#,
    )
    .unwrap_err();
    assert!(
        array.contains("arrays"),
        "expected an array error, got {array}"
    );

    let arguments = super::transpile(
        r#"
        public class Box {
            [GpuKernel(1)]
            public static int Id(int value) { return value; }
        }
        "#,
    )
    .unwrap_err();
    assert!(
        arguments.contains("attribute arguments"),
        "expected an attribute error, got {arguments}"
    );
}
