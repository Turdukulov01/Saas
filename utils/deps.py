from typing import Annotated

from fastapi import Depends
from aiogram.utils.web_app import WebAppInitData

from .funcs import auth

userDep = Annotated[WebAppInitData, Depends(auth)]