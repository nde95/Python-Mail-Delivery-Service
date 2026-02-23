class HashTable:
    def __init__(self, initial_capacity = 20):
        self.initial_capacity = initial_capacity
        self.package_list = [None] * initial_capacity

    # Determine index for incoming packages
    def _hash(self, key):
        return hash(key) % len(self.package_list)

    # Insert package into table
    def table_insert(self, key, package):
        table_index = self._hash(key)

        if self.package_list[table_index] is None or self.package_list[table_index] == "DELETED":
            self.package_list[table_index] = [key, package]

        else:
            # Scan remaining indexes and keep track of how many indexes have been scanned
            steps = 1

            while steps < len(self.package_list):
                new_index = (table_index + steps) % len(self.package_list)
                # Keep checking new indexes to see if they're occupied
                if self.package_list[new_index] is None or self.package_list[new_index] == "DELETED":
                    self.package_list[new_index] = [key, package]
                    return
                else:
                    steps = steps + 1

            # Empty slot not found in table, resize and insert again
            self.table_resize()
            self.table_insert(key, package)
            return


    # Helper function to scan hash table and return index if found
    def _probe_table(self, key):
        steps = 0
        max_steps = len(self.package_list)
        starting_index = self._hash(key)

        for steps in range(max_steps):
            index = (starting_index + steps) % max_steps
            bucket = self.package_list[index]

            if bucket is None:
                return None

            if bucket != "DELETED" and bucket[0] == key:
                return index

        # Not found and no "None" remaining
        return None

    # Look-up something in table
    def table_lookup(self, key):
        index = self._probe_table(key)

        if index is None:
            return None
        else:
            return self.package_list[index][1]


    # Delete from table
    def table_delete(self, key):
        index = self._probe_table(key)

        if index is None:
            return None
        else:
            # Use different status for index that was previously used to make probing easier
            self.package_list[index] = ["DELETED"]

    # Resize table if its found to be full
    def table_resize(self):
        new_table = HashTable(initial_capacity=self.initial_capacity * 2)

        for package in self.package_list:
            if package is not None and package[0] != "DELETED":
                new_table.table_insert(package[0], package[1])

        self.initial_capacity = new_table.initial_capacity
        self.package_list = new_table.package_list

