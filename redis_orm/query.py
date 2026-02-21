import redis, traceback
from .fields import LogicalExpression, Comparison
class Query:
    matchCount = 0
    _limit = 99
    def __init__(self, model, *criteria):
        self.model = model
        self.criteria = criteria
        self.results = []
        self._executed = False

    def limit(self, value):
        self._limit = value
        return self

    def _execute_query(self):
        if self._executed:
            return
        self._executed = True
        index_name = f"idx:{self.model.__name__.lower()}"
        query_string = []
        # print(f"index_name {index_name}")

        # Recursively build the query string
        def build_query(criterion):
            # print(f"criterion {criterion}")
            if isinstance(criterion, LogicalExpression):
                # Handle logical expression, recursively process left and right sides
                return f"({build_query(criterion.left)} {build_query(criterion.right)})"
            elif isinstance(criterion, Comparison):
                # Handle comparison directly
                field, operator, value = criterion.field, criterion.operator, criterion.value
                if operator == "==":
                    return f"@{field}:{value}"
                elif operator == "!=":
                    return f"@{field}:-{value}"
                elif operator == "<":
                    return f"@{field}:[-inf ({value}]"
                elif operator == "<=":
                    return f"@{field}:[-inf {value}]"
                elif operator == ">":
                    return f"@{field}:[({value} +inf]"
                elif operator == ">=":
                    return f"@{field}:[{value} +inf]"
        for criterion in self.criteria:
            # print(f"criterion {criterion}")
            query_string.append(build_query(criterion))
        # Join the parts to form the final query string
        final_query_string = " ".join(query_string)
        # print(f"index_name {index_name} | query_string |{final_query_string}|")
        # final_query_string = '@en:Please click on the animal @ln:bn'
        try:
            # print(f"Using _limit on query {self._limit}")
            search_result = self.model.get_conn().execute_command('FT.SEARCH', index_name, final_query_string, 'LIMIT', 0, self._limit)
            # print(f"search_result {search_result}")
            self.matchCount = search_result[0]
            self.results = [search_result[i] for i in range(1, len(search_result), 2)]
        except redis.exceptions.ResponseError as e:
            # print(f"Redis Search Error: {e}")
            self.results = []

    def all(self):
        """Return all results that match the query."""
        # return [self.model.get(pk.split(":")[-1]) for pk in self.results]
        self._execute_query()
        return self.model.getMany(self.results)

    def first(self):
        """Return the first result that matches the query."""
        self._execute_query()
        if self.results:
            return self.model.get(self.results[0].split(":")[-1])
        return None

    def count(self):
        return self.matchCount