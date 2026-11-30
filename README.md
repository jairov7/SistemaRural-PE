# SistemaRural-PE
Sistema de escritorio (Python + Tkinter) para el Centro de Salud Rural «Santa Rosa» (Chugur, Cajamarca).
Registra pacientes, personal, citas y atenciones, y genera reportes de gestión. Aplica los cinco principios SOLID
y guarda los datos en archivos TXT (el DNI solo como hash y máscara, Ley N.° 29733).

## Ejecutar
    python main.py          # requiere Python 3.8+ (Tkinter incluido; en Linux: sudo apt install python3-tk)
    pip install -r requirements.txt
    pytest -v               # 21 pruebas

## Estructura
- `sistema_rural/modelos`, `repositorios`, `servicios`, `vistas`: capas del sistema
- `main.py`: raíz de composición (inyección de dependencias)
- `docs/uml`: diagramas UML de SRP, OCP, LSP, ISP y DIP (`python docs/uml/generar_uml.py`, requiere Graphviz)
- `datos/`: archivos TXT generados al ejecutar (no se sube a Git)
