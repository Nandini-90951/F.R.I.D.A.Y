# Bolt's Journal

## 2024-08-09 - [Module-Level Global Block Syntax in Python]
**Learning:** In Python (specifically 3.12+), adding a `global` declaration inside a module-level block (like `if __name__ == '__main__':`) after the name has already been assigned/referenced at the module level can cause a `SyntaxError: name ... is assigned to before global declaration`.
**Action:** Do not declare `global` inside blocks that are already at module level scope.
