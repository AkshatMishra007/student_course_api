from pydantic import BaseModel
from typing import List

class AssignCourses(BaseModel):
    course_ids: List[int]
