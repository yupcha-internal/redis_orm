import hashlib, redis, json
from typing import Any, Union, Optional, Tuple
from typing import get_origin, get_args
from .fields import Field, Comparison, LogicalExpression
from .query import Query

model_registry = {}

class RedisORM:
    db = redis.Redis(host='localhost', port=6379, decode_responses=True)
    def __init_subclass__(cls, **kwargs):
        """Automatically register subclasses in the model_registry."""
        super().__init_subclass__(**kwargs)
        model_registry[cls.__name__] = cls

    def __init__(self, **kwargs):
        self._pk = None
        self._full_pk = None
        for field_name, field_type in self.__class__.__annotations__.items():
            if field_name in self.__class__.__dict__ and isinstance(self.__class__.__dict__[field_name], Field):
                value = kwargs.get(field_name, self.__class__.__dict__[field_name].default)
                setattr(self, field_name, value)

    def ttl(self):
        if not self._full_pk:
            raise ValueError("Primary key is not set.")
        return self.get_conn().ttl(self._full_pk)
    
    @classmethod
    def all(cls):
        pattern = f"{cls.__name__}:*"
        keys = cls.get_conn().keys(pattern)
        with cls.get_conn().pipeline() as pipe:
            for key in keys:
                pipe.type(key)
            types = pipe.execute()
        hash_keys = [key for key, key_type in zip(keys, types) if key_type == 'hash']
        return cls.getMany(hash_keys) if hash_keys else []

    @classmethod
    def count(cls):
        pattern = f"{cls.__name__}:*"
        keys = cls.get_conn().keys(pattern)
        with cls.get_conn().pipeline() as pipe:
            for key in keys:
                pipe.type(key)
            types = pipe.execute()
        hash_keys = [key for key, key_type in zip(keys, types) if key_type == 'hash']
        return len(hash_keys)

    @classmethod
    def get_ttl(cls, pk):
        full_pk = f"{cls.__name__}:{pk}"  # Corrected
        return cls.get_conn().ttl(full_pk)  # Corrected

    @classmethod
    def _get_index_metadata_key(cls):
        """Returns the Redis key used to store the hash of indexed fields for the class."""
        return f"{cls.__name__}:index:hash"

    @classmethod
    def _generate_index_hash(cls):
        """Generate a hash based on the indexed fields of the class."""
        indexed_fields = [
            field_name for field_name, field_type in cls.__annotations__.items()
            if isinstance(cls.__dict__[field_name], Field) and cls.__dict__[field_name].index
        ]
        hash_input = "|".join(sorted(indexed_fields)).encode('utf-8')
        return hashlib.sha256(hash_input).hexdigest()

    @classmethod
    def _get_stored_index_hash(cls):
        """Retrieve the stored index hash from Redis."""
        metadata_key = cls._get_index_metadata_key()
        return cls.get_conn().get(metadata_key)

    @classmethod
    def _store_index_hash(cls, index_hash):
        """Store the generated index hash in Redis."""
        metadata_key = cls._get_index_metadata_key()
        cls.get_conn().set(metadata_key, index_hash)

    @classmethod
    def _update_indexes(cls):
        """Check if the index state has changed and update the index if needed."""
        current_hash = cls._generate_index_hash()
        stored_hash = cls._get_stored_index_hash()
        indexed_fields = [
            field_name for field_name, field_type in cls.__annotations__.items()
            if isinstance(cls.__dict__[field_name], Field) and cls.__dict__[field_name].index
        ]

        if not indexed_fields:
            cls._remove_index_if_needed()
            cls._remove_stored_index_hash()
        else:
            if stored_hash != current_hash:
                cls._remove_index_if_needed()
                cls._create_index_if_needed()
                cls._store_index_hash(current_hash)

    @classmethod
    def _remove_stored_index_hash(cls):
        metadata_key = cls._get_index_metadata_key()
        cls.get_conn().delete(metadata_key)

    @classmethod
    def _drop_index_if_exists(cls):
        index_name = f"idx:{cls.__name__.lower()}"
        try:
            cls.get_conn().execute_command('FT.DROPINDEX', index_name)
        except redis.exceptions.ResponseError:
            pass

    @classmethod
    def _create_index_if_needed(cls):
        indexed_fields = []
        for field_name, field_type in cls.__annotations__.items():
            if isinstance(cls.__dict__[field_name], Field) and cls.__dict__[field_name].index:
                field_type_str = "NUMERIC" if field_type in [int, float] else "TEXT"
                indexed_fields.append((field_name, field_type_str))

        if indexed_fields:
            index_name = f"idx:{cls.__name__.lower()}"
            try:
                cls.get_conn().execute_command('FT.INFO', index_name)  # Check if the index already exists
            except redis.exceptions.ResponseError:
                schema = []
                for field_name, field_type_str in indexed_fields:
                    schema.extend([field_name, field_type_str])
                cls.get_conn().execute_command(
                    'FT.CREATE', index_name, 'ON', 'HASH', 'PREFIX', '1', f"{cls.__name__}:",
                    'SCHEMA', *schema
                )

    @classmethod
    def _remove_index_if_needed(cls):
        cls._drop_index_if_exists()

    @classmethod
    def get_conn(cls):
        if hasattr(cls, 'Meta') and hasattr(cls.Meta, 'database'):
            return cls.Meta.database
        if cls.db is not None:
            return cls.db
        raise ValueError("No Redis connection is configured.")

    @property
    def pk(self):
        return self._pk

    @pk.setter
    def pk(self, value):
        class_name = type(self).__name__
        self._full_pk = f"{class_name}:{value}"
        self._pk = value

    def save(self, update=None):
        if not self._full_pk:
            raise ValueError("Primary key (pk) must be set before saving.")
        self._create_index_if_needed()
        data = {}
        for field_name, field_type in self.__class__.__annotations__.items():
            if field_name in self.__class__.__dict__ and isinstance(self.__class__.__dict__[field_name], Field):
                value = getattr(self, field_name, self.__class__.__dict__[field_name].default)
                
                # FIX: Use isinstance(value, bool) to avoid treating 0/1 as False/True
                if value is None or isinstance(value, bool):
                    if field_type == str or self.is_optional(field_type, str):
                        value = ""
                    elif field_type == int or self.is_optional(field_type, int) or self.is_optional(field_type, float):
                        value = 0
                    elif field_type == bool or self.is_optional(field_type, bool):
                        if value == True:
                            value = 1
                        elif value == False:
                            value = 0
                    else:
                        pass
                elif field_type == dict:
                    value = json.dumps(value)
                data[field_name] = value

        self.get_conn().hset(self._full_pk, mapping=data)
        if not update:
            self.remove_ttl()

    def is_optional(self, field_type, base_type):
        return get_origin(field_type) is Union and base_type in get_args(field_type)

    @classmethod
    def get(cls, pk):
        full_pk = f"{cls.__name__}:{pk}"
        data = cls.get_conn().hgetall(full_pk)
        if data:
            for field_name, field_type in cls.__annotations__.items():
                # Safety check: skip if field doesn't exist in Redis
                if field_name not in data:
                    continue
                    
                value = data[field_name]
                if field_type == str or cls.is_optional(cls, field_type, str):
                    data[field_name] = None if value == '' else value 
                elif field_type == float or cls.is_optional(cls, field_type, float):
                    data[field_name] = float(value)
                elif field_type == int or cls.is_optional(cls, field_type, int):
                    data[field_name] = int(value)
                elif field_type == bool or cls.is_optional(cls, field_type, bool):
                    # Fixed: Use '1' to match what save() writes (not 'True')
                    data[field_name] = value == '1'
                elif field_type == dict:
                    data[field_name] = json.loads(value)
            instance = cls(**data)
            instance.pk = pk
            return instance
        return None

    @classmethod
    def getMany(cls, pks):
        with cls.get_conn().pipeline() as pipe:
            for pk in pks:
                pipe.hgetall(pk)
            records = pipe.execute()  # Execute all hgetall commands in bulk
            results = []
            for full_pk, data in zip(pks, records):
                if data:
                    for field_name, field_type in cls.__annotations__.items():
                        if field_name in data:
                            if field_type == float:
                                data[field_name] = float(data[field_name])
                            elif field_type == int:
                                data[field_name] = int(data[field_name])
                            elif field_type == bool:
                                data[field_name] = data[field_name] == '1'
                    instance = cls(**data)
                    instance.pk = full_pk.split(":", 1)[-1]
                    results.append(instance)
            return results

    @classmethod
    def find(cls, *conditions, **kwargs):
        """Find records based on conditions or field queries, but ensure the fields are indexed."""
        indexed_fields = {field_name for field_name, field in cls.__annotations__.items()
            if isinstance(cls.__dict__.get(field_name), Field) and cls.__dict__[field_name].index}
        comparisons = []
        def _process_condition(condition):
            """Helper function to process and validate individual conditions."""
            if isinstance(condition, Comparison):
                field_name = getattr(condition, "field", None)
                if isinstance(field_name, Field):
                    field_name = field_name.name  # Extract the field name if it's a Field object
                if field_name not in indexed_fields:
                    raise ValueError(f"Cannot query on field '{field_name}' because it is not indexed.")
                return condition
            elif isinstance(condition, LogicalExpression):
                # Recursively process the left and right sides of logical expressions (AND/OR conditions)
                left_conditions = _process_condition(condition.left)
                right_conditions = _process_condition(condition.right)
                operator = getattr(condition, 'operator', "AND")  # Extract the logical operator (default to "AND")
                return LogicalExpression(left_conditions, operator, right_conditions)
            else:
                raise ValueError(f"Unsupported condition type: {type(condition)}")
        # Handle conditions (Comparisons and LogicalExpressions)
        for condition in conditions:
            # print(f"condition {condition}")
            processed_condition = _process_condition(condition)
            comparisons.append(processed_condition)
        # Handle keyword arguments (e.g., HcapLan.find(en="value"))
        for field_name, value in kwargs.items():
            if hasattr(cls, field_name):
                field = getattr(cls, field_name)
                if isinstance(field, Field):
                    # Ensure that the field is indexed
                    if field_name not in indexed_fields:
                        raise ValueError(f"Cannot query on field '{field_name}' because it is not indexed.")
                    condition = field == value
                    comparisons.append(_process_condition(condition))
        # print(f"comparisons {comparisons}")
        return Query(cls, *comparisons)

    def update(self, **kwargs):
        for field, value in kwargs.items():
            if hasattr(self, field):
                setattr(self, field, value)
        self.save(update=True)

    def delete(self):
        if self._full_pk:
            self.get_conn().delete(self._full_pk)
        else:
            raise ValueError("Primary key (pk) must be set before deleting.")

    def expire(self, expire):
        if self._full_pk:
            self.get_conn().expire(self._full_pk, expire)
        else:
            raise ValueError("Primary key (pk) must be set before expiring.")
    
    def remove_ttl(self):
        if self._full_pk:
            self.get_conn().persist(self._full_pk)
        else:
            raise ValueError("Primary key (pk) must be set before removing ttl.")

    def __str__(self):
        return f"{self.__class__.__name__}(" + ", ".join(f"{key}={getattr(self, key)}" for key in self.__class__.__annotations__) + ")"

    def __repr__(self):
        return self.__str__()
