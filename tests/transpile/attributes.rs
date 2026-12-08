const RELU: &str = "\
pub fn relu(value: f32) -> f32 {
    if value < 0.0f32 {
        return 0.0f32;
    }
    return value;
}
";

#[test]
fn transpiles_relu_without_emitting_the_attribute() {
    let source = include_str!("../../examples/relu.cs");
    let method = csharp_to_rust::transpile_method(source).unwrap();
    assert_eq!(method.csharp_name, "Relu");
    assert_eq!(method.rust_name, "relu");
    assert_eq!(method.attributes, vec!["GpuKernel".to_string()]);
    assert_eq!(method.return_type, csharp_to_rust::PrimitiveType::F32);
    assert_eq!(
        method.parameters,
        vec![csharp_to_rust::Parameter {
            name: "value".to_string(),
            primitive_type: csharp_to_rust::PrimitiveType::F32,
        }]
    );
    assert_eq!(method.rust_source, RELU);
    assert!(!method.rust_source.contains("GpuKernel"));
    super::assert_compiles("relu", &method.rust_source);
}

#[test]
fn records_multiple_simple_attributes_as_metadata() {
    let method = csharp_to_rust::transpile_method(
        r#"
        public class Box {
            [GpuKernel]
            [Pure]
            public static int Id(int value) { return value; }
        }
        "#,
    )
    .unwrap();
    assert_eq!(
        method.attributes,
        vec!["GpuKernel".to_string(), "Pure".to_string()]
    );
    assert!(!method.rust_source.contains('['));
}
