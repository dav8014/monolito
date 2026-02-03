// Variables globales
const API_URL = 'http://localhost:8000';

// Cargar coches al iniciar
document.addEventListener('DOMContentLoaded', () => {
    // Guardar el HTML por defecto del mensaje de 'noData' para restaurarlo si hace falta
    const noDataEl = document.getElementById('noData');
    window._defaultNoDataHtml = noDataEl ? noDataEl.innerHTML : '';

    cargarCoches();
    document.getElementById('cocheForm').addEventListener('submit', guardarCoche);
    document.getElementById('cancelBtn').addEventListener('click', cancelarEdicion);
});

// 📥 Cargar todos los coches
async function cargarCoches() {
    const noDataEl = document.getElementById('noData');
    try {
        const response = await fetch(`${API_URL}/coches`);

        // Manejar caso donde el servidor responde 404: probablemente se esté ejecutando otra app
        if (response.status === 404) {
            try {
                const openapiResp = await fetch(`${API_URL}/openapi.json`);
                if (openapiResp.ok) {
                    const info = await openapiResp.json();
                    const title = info?.info?.title || '';
                    const serverMsg = title ? `Servidor en ${API_URL} responde ("${title}"), pero no tiene el endpoint /coches.` : `Servidor en ${API_URL} responde 404 en /coches.`;
                    mostrarAlerta(`Error: ${serverMsg}`, 'error');
                    if (noDataEl) noDataEl.innerHTML = `<i class='bx bx-folder-open'></i> No hay coches registrados. Nota: ${serverMsg}`;
                } else {
                    mostrarAlerta(`Error: Endpoint /coches no encontrado en ${API_URL} (404)`, 'error');
                    if (noDataEl) noDataEl.innerHTML = `<i class='bx bx-folder-open'></i> No hay coches registrados. Nota: /coches devolvió 404 en ${API_URL}`;
                }
            } catch (e) {
                mostrarAlerta(`Error: Endpoint /coches no encontrado en ${API_URL} (404)`, 'error');
                if (noDataEl) noDataEl.innerHTML = `<i class='bx bx-folder-open'></i> No hay coches registrados. Nota: no fue posible obtener /openapi.json de ${API_URL}`;
            }

            // Limpiar tabla
            document.getElementById('cochesBody').innerHTML = '';
            document.getElementById('cochesTable').style.display = 'none';
            if (noDataEl) noDataEl.style.display = 'block';
            return;
        }

        if (!response.ok) throw new Error('Error al cargar coches');
        
        const coches = await response.json();
        mostrarCoches(coches);
        
        document.getElementById('cochesTable').style.display = coches.length > 0 ? 'table' : 'none';
        if (noDataEl) {
            noDataEl.innerHTML = window._defaultNoDataHtml || noDataEl.innerHTML;
            noDataEl.style.display = coches.length === 0 ? 'block' : 'none';
        }
    } catch (error) {
        console.error('Error:', error);
        mostrarAlerta('Error al cargar los coches', 'error');
        // Limpiar tabla y mostrar mensaje de no data
        document.getElementById('cochesBody').innerHTML = '';
        document.getElementById('cochesTable').style.display = 'none';
        if (noDataEl) {
            noDataEl.innerHTML = window._defaultNoDataHtml || noDataEl.innerHTML;
            noDataEl.style.display = 'block';
        }
    } finally {
        // Asegurarnos de ocultar el spinner siempre
        document.getElementById('loading').style.display = 'none';
    }
}

// 📊 Mostrar coches en tabla
function mostrarCoches(coches) {
    const tbody = document.getElementById('cochesBody');
    tbody.innerHTML = '';
    
    coches.forEach(coche => {
        const fila = document.createElement('tr');
        const precio = Number(coche.precio) || 0;
        fila.innerHTML = `
            <td>${coche.id}</td>
            <td>${coche.marca}</td>
            <td>${coche.modelo}</td>
            <td>${coche.anio}</td>
            <td>$${precio.toFixed(2)}</td>
            <td>${coche.combustible}</td>
            <td>
                <span class="badge badge-${getEstadoClass(coche.estado)}">
                    ${coche.estado}
                </span>
            </td>
            <td>
                <button class="btn-icon" onclick="editarCoche(${coche.id})" title="Editar">
                    <i class='bx bx-edit'></i>
                </button>
                <button class="btn-icon btn-danger" onclick="confirmarEliminar(${coche.id})" title="Eliminar">
                    <i class='bx bx-trash'></i>
                </button>
            </td>
        `;
        tbody.appendChild(fila);
    });
}

// ➕ Guardar o actualizar coche
async function guardarCoche(e) {
    e.preventDefault();
    
    const cocheId = document.getElementById('cocheId').value;
    const datos = {
        marca: document.getElementById('marca').value,
        modelo: document.getElementById('modelo').value,
        anio: parseInt(document.getElementById('anio').value),
        precio: parseFloat(document.getElementById('precio').value),
        combustible: document.getElementById('combustible').value,
        estado: document.getElementById('estado').value
    };
    
    try {
        let response;
        let metodo;
        let url;
        
        if (cocheId) {
            // ACTUALIZAR
            metodo = 'PUT';
            url = `${API_URL}/coches/${cocheId}`;
        } else {
            // CREAR
            metodo = 'POST';
            url = `${API_URL}/coches`;
        }
        
        response = await fetch(url, {
            method: metodo,
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify(datos)
        });
        
        if (!response.ok) {
            const error = await response.json();
            throw new Error(error.detail || 'Error al guardar');
        }
        
        // ✅ Mostrar alerta
        const accion = cocheId ? 'actualizado' : 'creado';
        mostrarAlerta(`✓ Coche ${accion} correctamente`, 'success');
        
        // ♻️ Recargar tabla sin refrescar página
        await cargarCoches();
        
        // 🔄 Limpiar formulario
        cancelarEdicion();
        
    } catch (error) {
        console.error('Error:', error);
        mostrarAlerta('✗ ' + error.message, 'error');
    }
}

// ✏️ Editar coche
async function editarCoche(id) {
    try {
        const response = await fetch(`${API_URL}/coches/${id}`);
        if (!response.ok) throw new Error('Coche no encontrado');
        
        const coche = await response.json();
        
        // Llenar formulario
        document.getElementById('cocheId').value = coche.id;
        document.getElementById('marca').value = coche.marca;
        document.getElementById('modelo').value = coche.modelo;
        document.getElementById('anio').value = coche.anio;
        document.getElementById('precio').value = coche.precio;
        document.getElementById('combustible').value = coche.combustible;
        document.getElementById('estado').value = coche.estado;
        
        // Cambiar título y botones
        document.getElementById('form-title').innerHTML = '<i class="bx bx-edit"></i> Editar Coche';
        document.getElementById('submitBtn').textContent = 'Actualizar Coche';
        document.getElementById('cancelBtn').style.display = 'inline-block';
        
        // Scroll al formulario
        document.querySelector('.card').scrollIntoView({ behavior: 'smooth' });
        
    } catch (error) {
        console.error('Error:', error);
        mostrarAlerta('✗ Error al cargar el coche', 'error');
    }
}

// ❌ Confirmar eliminación
function confirmarEliminar(id) {
    if (confirm('¿Está seguro de que desea eliminar este coche?')) {
        eliminarCoche(id);
    }
}

// 🗑️ Eliminar coche
async function eliminarCoche(id) {
    try {
        const response = await fetch(`${API_URL}/coches/${id}`, {
            method: 'DELETE'
        });
        
        if (!response.ok) throw new Error('Error al eliminar');
        
        mostrarAlerta('✓ Coche eliminado correctamente', 'success');
        
        // ♻️ Recargar tabla sin refrescar página
        await cargarCoches();
        
    } catch (error) {
        console.error('Error:', error);
        mostrarAlerta('✗ Error al eliminar el coche', 'error');
    }
}

// 🔄 Cancelar edición
function cancelarEdicion() {
    document.getElementById('cocheForm').reset();
    document.getElementById('cocheId').value = '';
    document.getElementById('submitBtn').textContent = 'Guardar Coche';
    document.getElementById('cancelBtn').style.display = 'none';
    document.getElementById('form-title').innerHTML = '<i class="bx bx-plus-circle"></i> Agregar Nuevo Coche';
}

// 🎨 Obtener clase CSS para estado
function getEstadoClass(estado) {
    switch(estado) {
        case 'Disponible': return 'success';
        case 'Vendido': return 'danger';
        case 'Reservado': return 'warning';
        default: return 'info';
    }
}

// 📢 Mostrar alerta
function mostrarAlerta(mensaje, tipo = 'info') {
    // Crear elemento alerta
    const alerta = document.createElement('div');
    alerta.className = `alert alert-${tipo}`;
    alerta.textContent = mensaje;
    
    document.body.appendChild(alerta);
    
    // Auto-remover después de 3 segundos
    setTimeout(() => {
        alerta.style.animation = 'slideOut 0.3s ease-out';
        setTimeout(() => alerta.remove(), 300);
    }, 3000);
}
