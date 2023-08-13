class Sort:
    def sort(self, data: list, set: list):
        lists = sorted(zip(data, set), reverse=True)
        data, set = [t[0] for t in lists], [t[1] for t in lists]

        return set
