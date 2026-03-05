from fastapi import APIRouter, Depends, HTTPException, status, Body
from pydantic import BaseModel, constr

from app.config import Config
from app.project_management.project_manager import ProjectManager

router = APIRouter(prefix="/projectmanager")

@router.get("/project-dir")
def get_project_dir(config: Config = Depends(Config)):
    project_dir = config.get_projects_dir()
    return {"project_dir": project_dir}

class ProjectCreate(BaseModel):
    project: constr(min_length=1, max_length=100)

@router.post("/projects", status_code=status.HTTP_201_CREATED)
def create_project(project_data: ProjectCreate, project_manager: ProjectManager = Depends(ProjectManager)):
    try:
        project_manager.create_project(project_data.project)
        return {"message": f"Project '{project_data.project}' created successfully"}
    except ValueError as e:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail=str(e))

