from pydantic import BaseModel, model_validator


class Highscore(BaseModel):
    """Store and validate a single player highscore entry.

    Attributes:
        name: Player name (1 to 10 letters, numbers, or spaces).
        score: Player score as a non-negative integer.
    """

    name: str
    score: int

    @model_validator(mode="after")
    def validate_values(self) -> "Highscore":
        """Check that the player name and score follow the rules.

        Returns:
            The validated Highscore instance with a trimmed name.

        Raises:
            ValueError: If the name is empty, too long, has invalid
                characters, or if the score is negative.
        """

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
