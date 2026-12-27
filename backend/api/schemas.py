
from pydantic import BaseModel, Field, field_validator
from datetime import date


class KeluhanCreate(BaseModel):
    id_penghuni: int = Field(
        gt=0,
        description="ID penghuni harus lebih dari 0"
    )

    isi_keluhan: str = Field(
        min_length=5,
        max_length=500,
        description="Keluhan minimal 5 dan maksimal 500 karakter"
    )

    tanggal: date = Field(
        description="Tanggal keluhan dengan format YYYY-MM-DD"
    )

    @field_validator("isi_keluhan")
    @classmethod
    def validasi_isi_keluhan(cls, value):
        value = value.strip()

        if len(value) < 5:
            raise ValueError(
                "Isi keluhan minimal 5 karakter dan tidak boleh kosong."
            )

        return value
