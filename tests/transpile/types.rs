#[test]
fn maps_primitive_parameter_and_return_types() {
    assert_eq!(
        super::transpile(
            r#"
            public class Box {
                public static int Id(int value) { return value + 1; }
            }
            "#
        )
        .unwrap(),
        "pub fn id(value: i32) -> i32 {\n    i32::wrapping_add(value, 1)\n}\n"
    );
    assert_eq!(
        super::transpile(
            r#"
            public class Box {
                public static float Scale(float value) { return value + 2.0f; }
            }
            "#
        )
        .unwrap(),
        "pub fn scale(value: f32) -> f32 {\n    value + 2.0f32\n}\n"
    );
    assert_eq!(
        super::transpile(
            r#"
            public class Box {
                public static double Half(double value) { return value / 2.0; }
            }
            "#
        )
        .unwrap(),
        "pub fn half(value: f64) -> f64 {\n    value / 2.0f64\n}\n"
    );
    assert_eq!(
        super::transpile(
            r#"
            public class Box {
                public static bool Yes(bool value) { return true; }
            }
            "#
        )
        .unwrap(),
        "pub fn yes(value: bool) -> bool {\n    true\n}\n"
    );
}
