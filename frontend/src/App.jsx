import { useState } from 'react'
import axios from 'axios'

function App() {
  const [problema, setProblema] = useState('frozen_lake')
  const [algoritmo, setAlgoritmo] = useState('bfs')
  
  const [tablero, setTablero] = useState(null)
  const [estaEjecutando, setEstaEjecutando] = useState(false)

  const [visitados, setVisitados] = useState([])
  const [caminoFinal, setCaminoFinal] = useState([])
  const [estadoSokoban, setEstadoSokoban] = useState(null)
  const [estadoReinas, setEstadoReinas] = useState(null)
  const [estadoGato, setEstadoGato] = useState(null)

  const obtenerAlgoritmos = () => {
    switch(problema) {
      case 'frozen_lake': return ['BFS', 'DFS']
      case 'sokoban': return ['A*', 'GBFS']
      case '8_reinas': return ['Hill Climbing']
      case 'gato': return ['Minimax']
      default: return []
    }
  }

  const manejarCambioProblema = (e) => {
    const nuevoProblema = e.target.value;
    setProblema(nuevoProblema);
    if (nuevoProblema === 'frozen_lake') setAlgoritmo('bfs');
    if (nuevoProblema === 'sokoban') setAlgoritmo('a*');
    if (nuevoProblema === '8_reinas') setAlgoritmo('hill_climbing');
    if (nuevoProblema === 'gato') setAlgoritmo('minimax');
    
    setTablero(null)
    setVisitados([])
    setCaminoFinal([])
    setEstadoSokoban(null)
    setEstadoReinas(null)
    setEstadoGato(null)
  }

  const ejecutarBusqueda = async () => {
    setEstaEjecutando(true)
    setVisitados([])
    setCaminoFinal([])
    setEstadoSokoban(null)
    setEstadoReinas(null)
    setEstadoGato(null)

    try {
      const respuesta = await axios.post("http://localhost:8000/resolver", {
        problema: problema,
        algoritmo: algoritmo
      })

      const { grid, historial, camino_final } = respuesta.data
      
      if (problema !== '8_reinas' && problema !== 'gato') {
        setTablero(grid)
      }

      for (let i = 0; i < historial.length; i++) {
        let delay = 300;
        if (problema === 'sokoban') delay = 300;
        if (problema === '8_reinas') delay = 600;
        if (problema === 'gato') delay = 800; 

        await new Promise(resolve => setTimeout(resolve, delay))
        
        if (problema === 'frozen_lake') {
          setVisitados(prev => [...prev, historial[i]])
        } else if (problema === 'sokoban') {
          setEstadoSokoban(historial[i])
        } else if (problema === '8_reinas') {
          setEstadoReinas(historial[i])
          if (historial[i].reinicio) await new Promise(resolve => setTimeout(resolve, 600));
        } else if (problema === 'gato') {
          setEstadoGato(historial[i])
        }
      }

      await new Promise(resolve => setTimeout(resolve, 500))

      if (problema === 'frozen_lake') {
        setCaminoFinal(camino_final)
      } else if (problema === 'sokoban') {
        for (let i = 0; i < camino_final.length; i++) {
          await new Promise(resolve => setTimeout(resolve, 200))
          setEstadoSokoban(camino_final[i])
        }
      } else if (problema === '8_reinas') {
        setEstadoReinas(camino_final[0])
      } else if (problema === 'gato') {
        setEstadoGato(camino_final[0])
      }

    } catch (error) {
      console.error("Error al ejecutar la búsqueda:", error)
      alert("Error de conexión con el servidor.")
    } finally {
      setEstaEjecutando(false)
    }
  }

  const renderizarCelda = (fila, col, valor) => {
    if (problema === 'frozen_lake') {
      const esCamino = caminoFinal.some(([r, c]) => r === fila && c === col)
      const esVisitado = visitados.some(([r, c]) => r === fila && c === col)

      let bg = '#e9ecef'; let colorTexto = 'transparent'; let texto = '';
      if (esCamino) { bg = '#28a745'; colorTexto = 'white'; }
      else if (valor === 'S') { bg = '#0d6efd'; colorTexto = 'white'; texto = 'I'; } 
      else if (valor === 'G') { bg = '#ffc107'; colorTexto = 'black'; texto = 'M'; } 
      else if (esVisitado) { bg = '#17a2b8'; colorTexto = 'white'; }
      else if (valor === 'H') { bg = '#343a40'; colorTexto = 'transparent'; }

      return (
        <div key={`${fila}-${col}`} className="d-flex align-items-center justify-content-center fw-bold rounded shadow-sm"
             style={{ width: '60px', height: '60px', fontSize: '18px', transition: 'background-color 0.3s', backgroundColor: bg, color: colorTexto }}>
          {texto}
        </div>
      )
    }

    if (problema === 'sokoban') {
      let bg = '#e9ecef';
      let contenidoInterno = null;
      
      if (valor === 'W') { bg = '#495057'; } 
      else if (valor === 'G') { 
        contenidoInterno = <div style={{width: '16px', height: '16px', border: '3px solid #28a745', borderRadius: '50%'}}></div>; 
      }

      if (estadoSokoban) {
        const esJugador = estadoSokoban.jugador[0] === fila && estadoSokoban.jugador[1] === col;
        const esCaja = estadoSokoban.cajas.some(c => c[0] === fila && c[1] === col);

        if (esJugador) {
          contenidoInterno = <div className="bg-primary rounded-circle shadow-sm" style={{width: '35px', height: '35px'}}></div>;
        } else if (esCaja) {
          contenidoInterno = <div style={{width: '40px', height: '40px', backgroundColor: '#8b5a2b', border: '2px solid #5c3a21', borderRadius: '4px'}} className="shadow-sm"></div>;
        }
      }

      return (
        <div key={`${fila}-${col}`} className="d-flex align-items-center justify-content-center rounded shadow-sm"
             style={{ width: '60px', height: '60px', backgroundColor: bg }}>
          {contenidoInterno}
        </div>
      )
    }
  }

  const renderizarTableroReinas = () => {
    if (!estadoReinas) return <div className="text-muted p-5">Esperando inicialización...</div>;
    const { tablero, ataques, reinicio } = estadoReinas;

    return (
      <div className="d-flex flex-column align-items-center w-100">
        <div className="d-flex justify-content-between w-100 mb-4 px-4">
          <div className="text-center p-3 bg-light rounded border flex-fill mx-2 shadow-sm">
            <h6 className="text-muted text-uppercase mb-1" style={{ fontSize: '12px' }}>Ataques</h6>
            <h3 className={`fw-bold mb-0 ${ataques === 0 ? 'text-success' : 'text-danger'}`}>{ataques}</h3>
          </div>
          <div className="text-center p-3 bg-light rounded border flex-fill mx-2 shadow-sm d-flex flex-column justify-content-center">
            <h6 className="text-muted text-uppercase mb-1" style={{ fontSize: '12px' }}>Estado</h6>
            {reinicio ? <span className="badge bg-warning text-dark px-3 py-2">Reinicio Aleatorio</span> : ataques === 0 ? <span className="badge bg-success px-3 py-2">Óptimo Global</span> : <span className="badge bg-primary px-3 py-2">Escalando</span>}
          </div>
        </div>
        <div style={{ display: 'grid', gridTemplateColumns: 'repeat(8, 50px)', border: '4px solid #343a40', borderRadius: '4px' }} className="shadow">
          {Array.from({ length: 8 }).map((_, fila) => 
            Array.from({ length: 8 }).map((_, col) => {
              const tieneReina = tablero[col] === fila;
              return (
                <div key={`${fila}-${col}`} className="d-flex align-items-center justify-content-center" style={{ width: '50px', height: '50px', backgroundColor: (fila + col) % 2 === 1 ? '#6c757d' : '#f8f9fa' }}>
                  {tieneReina && <div className="rounded-circle shadow-sm" style={{width: '32px', height: '32px', backgroundColor: '#dc3545', border: '3px solid white'}}></div>}
                </div>
              )
            })
          )}
        </div>
      </div>
    );
  }

  const renderizarTableroGato = () => {
    if (!estadoGato) return <div className="text-muted p-5">Esperando inicialización...</div>;
    const { tablero, turno, ganador } = estadoGato;

    return (
      <div className="d-flex flex-column align-items-center w-100">
        <div className="w-100 mb-4 px-4">
          <div className="text-center p-3 bg-light rounded border shadow-sm">
            <h6 className="text-muted text-uppercase mb-2" style={{ fontSize: '13px' }}>Estado de la Partida</h6>
            {ganador ? (
              <h4 className={`fw-bold mb-0 ${ganador === 'Empate' ? 'text-secondary' : 'text-success'}`}>
                {ganador === 'Empate' ? 'Empate' : `Ganador: ${ganador}`}
              </h4>
            ) : (
              <h5 className="fw-bold mb-0 text-primary">
                Turno: <span className={turno === 'X' ? 'text-info' : 'text-danger'}>{turno}</span>
              </h5>
            )}
          </div>
        </div>

        <div style={{ display: 'grid', gridTemplateColumns: 'repeat(3, 100px)', gap: '8px', backgroundColor: '#343a40', padding: '8px', borderRadius: '8px' }} className="shadow">
          {tablero.map((celda, index) => (
            <div key={index} className="d-flex align-items-center justify-content-center bg-white" style={{ width: '100px', height: '100px', fontSize: '60px', fontWeight: 'bold' }}>
              <span className={celda === 'X' ? 'text-info' : 'text-danger'}>{celda}</span>
            </div>
          ))}
        </div>
      </div>
    );
  }

  return (
    <div className="container-fluid py-4" style={{ backgroundColor: '#f8f9fa', minHeight: '100vh' }}>
      <h2 className="text-center text-primary mb-4 fw-bold">Visualizador de Búsqueda</h2>
      
      <div className="row mx-2">
        <div className="col-md-3">
          <div className="card shadow-sm border-0">
            <div className="card-body">
              <h5 className="card-title mb-4 fw-bold text-secondary">Configuración</h5>
              
              <div className="mb-3">
                <label className="form-label fw-semibold text-muted">Problema:</label>
                <select className="form-select border-secondary" value={problema} onChange={manejarCambioProblema} disabled={estaEjecutando}>
                  <option value="frozen_lake">Frozen Lake</option>
                  <option value="sokoban">Sokoban</option> 
                  <option value="8_reinas">8 Reinas</option>
                  <option value="gato">Tic-Tac-Toe</option>
                </select>
              </div>

              <div className="mb-4">
                <label className="form-label fw-semibold text-muted">Algoritmo:</label>
                <select className="form-select border-secondary" value={algoritmo} onChange={(e) => setAlgoritmo(e.target.value)} disabled={estaEjecutando}>
                  {obtenerAlgoritmos().map(alg => (
                    <option key={alg} value={alg.toLowerCase()}>{alg}</option>
                  ))}
                </select>
              </div>

              <button 
                className="btn btn-primary w-100 fw-bold shadow-sm" 
                onClick={ejecutarBusqueda}
                disabled={estaEjecutando}
              >
                {estaEjecutando ? "Ejecutando..." : "Iniciar"}
              </button>
            </div>
          </div>
        </div>

        <div className="col-md-9">
          <div className="card shadow-sm border-0 h-100" style={{ minHeight: '500px' }}>
            <div className="card-body d-flex flex-column align-items-center justify-content-center">
              
              {problema === '8_reinas' ? (
                renderizarTableroReinas()
              ) : problema === 'gato' ? (
                renderizarTableroGato()
              ) : tablero ? (
                <div style={{ display: 'grid', gridTemplateColumns: `repeat(${tablero[0].length}, 60px)`, gap: '5px' }} className="p-4 bg-light rounded border shadow-sm">
                  {tablero.map((fila, i) => 
                    fila.map((celda, j) => renderizarCelda(i, j, celda))
                  )}
                </div>
              ) : (
                <div className="border border-2 border-dashed rounded p-5 text-center text-muted w-75">
                  Esperando inicialización...
                </div>
              )}

            </div>
          </div>
        </div>
      </div>
    </div>
  )
}

export default App