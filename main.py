from fastapi import FastAPI, Query, Body, HTTPException

# Inicializar la aplicación 
app = FastAPI(title='Mini Blog')

# en mayúsculas porque es constante  
BLOG_POST = [
    {
        "id":1,
        "title": "Hola desde el FastAPI",
        "content": "Mi primer post con fastAPI"
    },
    {
        "id":2,
        "title": "2DO POST",
        "content": "Mi segundo post con fastAPI"
    },
    {
        "id":3,
        "title": "Django vs FastAPI",
        "content": "Mi tercer post con fastAPI"
    }
]

@app.get("/") # se le pasa la ruta que tendrá el endpoint - / es la ruta raíz
def home():
    return {'message': 'Bienvenidos a Mini Blog por Arely'}


# Query params - nos ayudan a filtrar, buscar o personalizar una respuesta (datos dinámicos dentro de los enpoints)


# mostrar los post predeterminados que se crearon anteriormente 
@app.get("/post") # el query deberá ser de tipo string o puede no haber query 
def list_post(query: str | None = Query(default= None, description="Texto para buscar por el título")): # la función QUery() nos ayudará a personalizar el dato query 
                                        # default es si es o no opcional | descripción es lo que hará el query 
    if query: # si existe un query
        
        # otra forma de resumir toda la lógica en una sola linea:
        results = [post for post in BLOG_POST if query.lower() in post["title"].lower()] # si es verdadero todo el proceso, en automático se guardará en la lista de results 
        
        #results = [] # lista para guardar los resultados 
        #for post in BLOG_POST: # For para evaluar si en la lista de BLOG_POST está el título del query que vendrá en el endpoint 
        #    if query.lower() in post["title"].lower(): # comparar 
        #        results.append(post) # si se encontró, agregarlo a la lista 
            
        return {"data": results, "query":query} # retornar la lista de resultados 
    return {"data": BLOG_POST}          

# PATH PARAMETERS - Los parámetros de ruta definen un recurso exacto que nosotros queramos, (/path/id)

@app.get("/post/{post_id}")
def get_post(post_id: int, include_content: bool | None = Query(default= True, description="Indica si se debe incluir el contenido del post")):
    for post in BLOG_POST:
        if post["id"] == post_id:
            if not include_content: # si el query es falso 
                return {
                    "data": {
                        "id": post["id"], 
                        "title": post["title"]
                    }
                }
            return {"data": post}
        
    return {"error":"Id de post no encontrado "}

# METODO POST

@app.post("/post") # puede ser la misma ruta mientras el metodo get/post sea distinto 
def create_post(post: dict = Body(...)): # Si ponemos None en el body, es que el post es opcional, si queremos que sea obligatorio, pondremos "..." 
    
    if "title" not in post or "content" not in post: # evaluar si hay title y content 
        return {"Error": "Title y content son requeridos"}
    
    if not str(post["title"]).strip(): # verificar que el titulo no esté vacío | strip quita espacios en blanco 
        return {"error":"Title no debe estar vacío"}
    
    new_id = (BLOG_POST[-1]["id"]+1) if BLOG_POST else 1 # conseguir de BLOG_POST el último id y aumentarle 1, a menos que BLOG_POST esté vacío 
    
    new_post = {"id": new_id, "title":post["title"],"content":post["content"]}
    
    BLOG_POST.append(new_post)
    return {"message": "Post creado", "data":new_post}

# MÉTODO PUT 

@app.put("/post/{post_id}") # dar el ID del post a actualizar
def update_post(post_id:int, data:dict = Body(...)): # pedir el id del post a buscar y la información que se va a actualizar, por eso el body
    for post in BLOG_POST: # buscar en toda la lista de post
        if post["id"] == post_id: # verificar que coincidan 
            if "title" in data: post["title"] = data["title"] # actualizar valores
            if "content" in data: post["content"] = data["content"] # actualizar valores
            
            return {"message":"Post actualizado", "data": post} # retornar valor actualizado y mensaje de exito 
    
    raise HTTPException(status_code=404, detail="Post no encontrado") # mensaje de error 


# MÉTODO DELETE
@app.delete("/post/{post_id}", status_code=204) # el 204 es que todo salió bien y no quiero regresar nada (si la función llega al return que no retorna nada)
def delete_post(post_id:int):
    for index, post in enumerate(BLOG_POST):
        if post["id"] == post_id:
            BLOG_POST.pop(index) # quitar por el índice de BLOG_POST y no por el ID, esto en caso de que haya duplicados, u otos casos 
            return
    
    raise HTTPException(status_code=404, detail="Post no encontrado")


# LEVANTAR EL SERVIDOR CON FASTAPI 
# fastapi dev main.py

# LEVANTAR EL SERVIDOR CON UVICORN
# uvicorn main:app --reload

# VER LA DOCUMENTACIÓN 
# desde la carpeta raíz, escirbir una de las siguientes opciones:
# /docs
# /redoc

# MÉTODOS HTTP 
# GET - Obtener/recuperar datos 
# POST - Crear o cambiar algo dentro del servidor
# PUT - Actualizar TODA la información 
# DELETE - Elimina recursos 
# PATCH - Actualiza de forma parcial

# HTTP Code Status
# 2xx - Succes / Éxito. Todo salió bien 
#   200 - Succes/OK - Petición exitosa 
#   201 - Created - Se creó un nuevo recurso 
#   202 - Accepted - Petición aceptada pero aún no procesada
#
# 3xx - Redirection
#   301 - Permanent Redirection - El recurso al que estas queriendo acceder, se ha movido de forma permanente 
#   302 - Temporary Redirect - De forma temporal, el recurso no está disponible
#   303 - Not modified - El recurso no ha cambiado desde la última solicitud
#
# 4xx - Client Error - Error de quien lo solicita (el cliente)
#   401 - Unauthorized Error - No hay autorización del usuario para lo que este quiere acceder 
#   403 - Forbiden - Acceso denegado
#   404 - Not Found - El recurso solicitado no existe 
#
# 5xx - Server Error (errores del programador)
#   501 - Not implemented - El servidor no soporta lo que se está pidiendo
#   502 - Bad Gateway - El servidor recibe una respuesta inválida de otro servidor 
#   503 - Service Unavailable - Servicio no disponible