from pydantic import BaseModel, model_validator


class Highscore(BaseModel):
    name: str
    score: int

    @model_validator(mode="after")
    def validate_values(self) -> "Highscore":

        clean_name = self.name.strip()
        if not clean_name:
            raise ValueError("Highscore name can not be empty")

        if len(clean_name) > 10:
            raise ValueError("Highscore name max length is 10")

        if not all(c.isalnum() or c == " " for c in clean_name):
            raise ValueError("Highscore name has invalid characters")

        if self.score < 0:
            raise ValueError("Highscore score can not be negative")

        self.name = clean_name
        return self
