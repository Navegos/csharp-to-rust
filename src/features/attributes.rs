use tree_sitter::Node;

use crate::check::{concrete, location, node_text, significant_children};

pub(crate) fn method_attributes(method: Node, source: &str) -> Result<Vec<String>, String> {
    let mut names = Vec::new();
    for child in significant_children(method) {
        if child.kind() == "attribute_list" {
            names.extend(attribute_names(child, source)?);
        }
    }
    Ok(names)
}

pub(crate) fn attribute_names(list: Node, source: &str) -> Result<Vec<String>, String> {
    let mut names = Vec::new();
    for child in significant_children(list) {
        match child.kind() {
            "attribute_target_specifier" => {
                return Err(format!(
                    "attribute targets are not supported at {}",
                    location(child)
                ));
            }
            "attribute" => names.push(simple_attribute_name(child, source)?),
            other => {
                return Err(format!(
                    "unsupported attribute syntax '{other}' at {}",
                    location(child)
                ));
            }
        }
    }
    if names.is_empty() {
        return Err(format!("expected an attribute name at {}", location(list)));
    }
    Ok(names)
}

pub(crate) fn simple_attribute_name(attribute: Node, source: &str) -> Result<String, String> {
    for child in significant_children(attribute) {
        if child.kind() == "attribute_argument_list" {
            return Err(format!(
                "attribute arguments are not supported at {}",
                location(child)
            ));
        }
    }
    let name = attribute
        .child_by_field_name("name")
        .ok_or_else(|| format!("attribute is missing a name at {}", location(attribute)))?;
    let name = concrete(name);
    if name.kind() != "identifier" {
        return Err(format!(
            "only simple attribute names are supported at {}",
            location(name)
        ));
    }
    Ok(node_text(name, source).to_string())
}

use super::{Feature, accept, reject, row};

pub(crate) const ROWS: &[Feature] = &[row(
    "simple attributes",
    "A simple name is kept as metadata and is not emitted. Arguments and qualified names are refused.",
    &[],
    &[
        accept(
            "public class Box { [GpuKernel] public static int Id(int value) { return value; } }",
        ),
        reject(
            "public class Box { [GpuKernel(1)] public static int Id(int value) { return value; } }",
        ),
        reject(
            "public class Box { [System.Obsolete] public static int Id(int value) { return value; } }",
        ),
    ],
)];
