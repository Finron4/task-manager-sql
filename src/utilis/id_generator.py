from uuid import uuid4

class GenerateID:

    @staticmethod
    def generate_random_id() -> str:
        return str(uuid4())
