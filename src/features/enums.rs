use super::{Feature, reject, row};

// An enum declaration is still refused by `method::single_class`. The check
// and emit functions belong in this file once enums are lowered.

pub(crate) const ROWS: &[Feature] = &[row(
    "enums",
    "An enum declaration is refused.",
    &[],
    &[reject("public enum Color { Red }")],
)];
