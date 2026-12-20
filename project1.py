from fastapi import FastAPI, HTTPException,Path,Query
from pydantic import BaseModel,Field
from typing import Annotated,Literal,Optional
from fastapi.responses import JSONResponse
import json

app = FastAPI()

class task_management(BaseModel):
    id : Annotated[str, Field(..., description = 'please enter task id',examples = ['T001']) ]
    title : Annotated[str, Field(..., description='enter title of the task')]
    description : Annotated[str, Field(..., description='explain how this task is going to be performed')]
    completion : Annotated[bool,Field(..., description="is task completed",examples =['True'])]
    priority : Annotated[Literal['High','Intermediate','Low'],Field(...,description='Rank the task priority',examples =['High'])]

def load_data():
    with open('task_manager.json','r')  as f:
        data = json.load(f)
        return data

def save_data(data):
    with open('task_manager.json','w')  as f:
        json.dump(data,f)

@app.post('/create')    
def create(task:task_management):
    data = load_data()

    if task.id in data:
        return HTTPException(status_code= 409, detail='task already exist')

    data[task.id] = task.model_dump(exclude = ['id'])

    save_data(data)

    raise JSONResponse(status_code=201, content = 'task created successfully')

@app.get('/')
def hello():
    return("Welcome to TaskManagement system") 


@app.get('/task/{task_id}')
def task_pt(task_id:str = Path(..., description = 'enter task id you want to get from database',examples = 'T001')):
    data = load_data()
    if task_id in data:
        return(data[task_id])

class task_managementupdate(BaseModel):
    
    title : Annotated[Optional[str], Field(default=None)]
    description : Annotated[Optional[str], Field( default=None)]
    completion : Annotated[Optional[bool],Field(default=None)]
    priority : Annotated[Optional[Literal['High','Intermediate','Low']],Field(default=None)] 

@app.put('/update/{task_id}')
def update(task_id : str, task_update :task_managementupdate ):
    data = load_data()
    if task_id not in data:
        raise HTTPException(status_code= 404 , detail= 'task does not exist')
    existing_taskinfo = data[task_id]
    update_taskinfo = task_update.model_dump(exclude_unset=True)

    for key,value in update_taskinfo.items():
        existing_taskinfo[key] = value

    data[task_id]    = existing_taskinfo
    save_data(data)

    return JSONResponse(status_code=200 , content= 'task updated sucessfully')
    

@app.delete('/delete/{task_id}') 
def task_delete(task_id : str):
    data = load_data()
    if task_id not in data:
        raise HTTPException(status_code= 409, detail='task not found')

    del data[task_id]
    save_data(data)

    return JSONResponse(status_code=200, content='task deleted sucessfully')