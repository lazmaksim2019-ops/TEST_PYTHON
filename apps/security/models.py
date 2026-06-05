from django.db import models


class TokenBlacklist(models.Model):
    jti = models.CharField(max_length=255, unique=True)
    token = models.TextField()
    expires_at = models.DateTimeField()
    blacklisted_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        verbose_name_plural = "Token blacklist"
        ordering = ["-blacklisted_at"]

    def __str__(self) -> str:
        return f"Token {self.jti} blacklisted at {self.blacklisted_at}"
