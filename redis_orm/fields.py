class Field:
    def __init__(self, default=None, index=False):
        self.default = default
        self.index = index
        self.name = None

    def __set_name__(self, owner, name):
        self.name = name

    def __set__(self, instance, value):
        # Check if we are changing the index property
        if isinstance(value, Field):
            if value.index != self.index:  # Only update if the index is changing
                self.index = value.index
                instance.__class__._update_indexes()  # Trigger index update on change
        instance.__dict__[self.name] = value

    def __eq__(self, other):
        if self.name is None:
            raise ValueError("Field name has not been set.")
        return Comparison(self.name, "==", other)

    def __ne__(self, other):
        return Comparison(self.name, "!=", other)

    def __lt__(self, other):
        return Comparison(self.name, "<", other)

    def __le__(self, other):
        return Comparison(self.name, "<=", other)

    def __gt__(self, other):
        return Comparison(self.name, ">", other)

    def __ge__(self, other):
        return Comparison(self.name, ">=", other)

class Comparison:
    def __init__(self, field, operator, value):
        self.field = field
        self.operator = operator
        self.value = value

    def __repr__(self):
        return f"<Comparison: {self.field} {self.operator} {self.value}>"

    def __str__(self):
        if self.operator == "==":
            return f"@{self.field}:{{{self.value}}}"
        elif self.operator == "!=":
            return f"@{self.field}:-{{{self.value}}}"
        return f"@{self.field}:{self.operator}{self.value}"

    # def __and__(self, other):
    #     return LogicalExpression(self, other)
    def __and__(self, other):
        # Pass the logical operator "AND" explicitly
        return LogicalExpression(self, "AND", other)

    def __or__(self, other):
        # Pass the logical operator "OR" explicitly
        return LogicalExpression(self, "OR", other)

class LogicalExpression:
    def __init__(self, left, operator, right):
        self.left = left
        self.operator = operator
        self.right = right

    def __str__(self):
        # Represent the logical expression using the operator (e.g., AND, OR)
        return f"({self.left} {self.operator} {self.right})"
