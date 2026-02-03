from fastapi import FastAPI, HTTPException
from fastapi.responses import Response, FileResponse
from fastapi.staticfiles import StaticFiles
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, EmailStr, Field, field_validator
from typing import Optional, List
import re
from pathlib import Path

# Importamos las funciones que consultan/insertan/eliminan en MySQL
from app.database import (
    fetch_all_coches, 
    insert_coche, 
    delete_coche,
    fetch_coche_by_id,
    update_coche
)


# Modelo base para Coche con validaciones
class CocheBase(BaseModel):
    marca: str = Field(
        ...,
        min_length=2,
        max_length=100,
        description="Marca del coche",
        examples=["Toyota", "Tesla", "Volkswagen"]
    )
    modelo: str = Field(
        ...,
        min_length=2,
        max_length=100,
        description="Modelo del coche",
        examples=["Corolla", "Model 3", "Golf"]
    )
    anio: int = Field(
        ...,
        ge=1900,
        le=2100,
        description="Año de fabricación",
        examples=[2023, 2024, 2021]
    )
    precio: float = Field(
        ...,
        gt=0,
        description="Precio del coche",
        examples=[25500.00, 42000.00]
    )
    combustible: str = Field(
        default="Gasolina",
        description="Tipo de combustible",
        examples=["Gasolina", "Diesel", "Eléctrico", "Híbrido"]
    )
    estado: str = Field(
        default="Disponible",
        description="Estado del coche",
        examples=["Disponible", "Vendido", "Reservado"]
    )
    
    @field_validator('marca', 'modelo')
    @classmethod
    def validar_marca_modelo(cls, v: str) -> str:
        """Valida marca y modelo."""
        if not v or not v.strip():
            raise ValueError('El campo no puede estar vacío')
        
        v = v.strip()
        
        if len(v) < 2:
            raise ValueError('Debe tener al menos 2 caracteres')
        
        if len(v) > 100:
            raise ValueError('No puede exceder 100 caracteres')
        
        return v.title()
    
    @field_validator('anio')
    @classmethod
    def validar_anio(cls, v: int) -> int:
        """Valida el año."""
        if v < 1900 or v > 2100:
            raise ValueError('Año debe estar entre 1900 y 2100')
        return v
    
    @field_validator('precio')
    @classmethod
    def validar_precio(cls, v: float) -> float:
        """Valida el precio."""
        if v <= 0:
            raise ValueError('El precio debe ser mayor a 0')
        return round(v, 2)
    
    @field_validator('combustible', 'estado')
    @classmethod
    def validar_opciones(cls, v: str) -> str:
        """Valida que combustible y estado sean valores válidos."""
        v = v.strip()
        
        combustibles_validos = ['Gasolina', 'Diesel', 'Eléctrico', 'Híbrido']
        estados_validos = ['Disponible', 'Vendido', 'Reservado']
        
        if v in combustibles_validos or v in estados_validos:
            return v
        
        return v


# Modelo para crear coche (sin ID)
class CocheCreate(CocheBase):
    pass


# Modelo para actualizar coche (sin ID)
class CocheUpdate(CocheBase):
    pass


# Modelo completo de Coche (con ID)
class Coche(CocheBase):
    id: int


app = FastAPI(
    title="Concesionario API REST",
    description="API REST para gestión de coches en un concesionario",
    version="1.0.0"
)

# Configurar CORS para permitir solicitudes del frontend
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # En producción, especificar los orígenes permitidos
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Configurar archivos estáticos
app.mount("/static", StaticFiles(directory="app/static"), name="static")

# Ruta para servir el HTML principal
@app.get("/", include_in_schema=False)
async def root():
    """Sirve la página HTML principal."""
    return FileResponse("app/templates/pages/index.html", media_type="text/html")


# --- Endpoint de health check ---
@app.get("/ping")
def ping():
    """
    Endpoint de health check para verificar que la API está funcionando.
    """
    return {"message": "pong"}


# --- Endpoint para favicon (evita 404 en navegadores) ---
@app.get("/favicon.ico", include_in_schema=False)
async def favicon():
    """
    Endpoint para manejar peticiones de favicon del navegador.
    Retorna 204 (sin contenido) para evitar logs de error.
    """
    return Response(status_code=204)


# --- Endpoint para listar todos los coches ---
@app.get("/coches", response_model=List[Coche])
def listar_coches():
    """
    Obtiene la lista completa de coches desde la base de datos.
    """
    rows = fetch_all_coches()
    return [Coche(**row) for row in rows]


# --- Endpoint para obtener un coche por ID ---
@app.get("/coches/{coche_id}", response_model=Coche)
def obtener_coche(coche_id: int):
    """
    Obtiene un coche específico por su ID.
    """
    coche = fetch_coche_by_id(coche_id)
    
    if not coche:
        raise HTTPException(status_code=404, detail="Coche no encontrado")
    
    return Coche(**coche)


# --- Endpoint para crear un nuevo coche ---
@app.post("/coches", response_model=Coche, status_code=201)
def crear_coche(coche: CocheCreate):
    """
    Crea un nuevo coche en la base de datos.
    Los datos son validados automáticamente por Pydantic.
    """
    coche_id = insert_coche(
        coche.marca,
        coche.modelo,
        coche.anio,
        coche.precio,
        coche.combustible,
        coche.estado
    )
    
    return Coche(
        id=coche_id,
        marca=coche.marca,
        modelo=coche.modelo,
        anio=coche.anio,
        precio=coche.precio,
        combustible=coche.combustible,
        estado=coche.estado
    )


# --- Endpoint para actualizar un coche ---
@app.put("/coches/{coche_id}", response_model=Coche)
def actualizar_coche(coche_id: int, coche: CocheUpdate):
    """
    Actualiza los datos de un coche existente.
    Los datos son validados automáticamente por Pydantic.
    """
    # Verificar que el coche existe
    coche_actual = fetch_coche_by_id(coche_id)
    if not coche_actual:
        raise HTTPException(status_code=404, detail="Coche no encontrado")
    
    # Realizar la actualización
    actualizado = update_coche(
        coche_id,
        coche.marca,
        coche.modelo,
        coche.anio,
        coche.precio,
        coche.combustible,
        coche.estado
    )
    
    if not actualizado:
        raise HTTPException(status_code=400, detail="Error al actualizar el coche")
    
    # Retornar los datos actualizados desde la BD
    coche_actualizado = fetch_coche_by_id(coche_id)
    return Coche(**coche_actualizado)


# --- Endpoint para eliminar un coche ---
@app.delete("/coches/{coche_id}", status_code=204)
def eliminar_coche(coche_id: int):
    """
    Elimina un coche de la base de datos por su ID.
    """
    eliminado = delete_coche(coche_id)
    
    if not eliminado:
        raise HTTPException(status_code=404, detail="Coche no encontrado")
    
    return None
