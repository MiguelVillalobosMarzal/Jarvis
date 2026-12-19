# calculadora.ps1 - Pulsa los botones de la Calculadora de Windows, uno a uno.
#
# Lo usa calculadora.py. Recibe las teclas ya traducidas a nombres de botón
# (por ejemplo: "num2Button plusButton num2Button equalButton").
# Usa "UI Automation", la tecnología de accesibilidad de Windows: encuentra cada
# botón por su identificador y lo pulsa. No depende de qué ventana esté delante
# ni del idioma de Windows.

param(
    [Parameter(Mandatory = $true)][string]$Botones,
    [switch]$Cientifica
)

Add-Type -AssemblyName UIAutomationClient, UIAutomationTypes
$AE = [Windows.Automation.AutomationElement]
$raiz = $AE::RootElement

# 1) Esperar a que exista la ventana de la Calculadora (hasta ~6 s)
$ventana = $null
for ($i = 0; $i -lt 40 -and -not $ventana; $i++) {
    Start-Sleep -Milliseconds 150
    foreach ($v in $raiz.FindAll([Windows.Automation.TreeScope]::Children, [Windows.Automation.Condition]::TrueCondition)) {
        if ($v.Current.Name -match '^(Calculadora|Calculator)') { $ventana = $v; break }
    }
}
if (-not $ventana) { Write-Output "NO_VENTANA"; exit 1 }

function Pulsar([string]$id) {
    $cond = New-Object Windows.Automation.PropertyCondition($AE::AutomationIdProperty, $id)
    for ($i = 0; $i -lt 20; $i++) {
        $boton = $ventana.FindFirst([Windows.Automation.TreeScope]::Descendants, $cond)
        if ($boton) {
            $boton.GetCurrentPattern([Windows.Automation.InvokePattern]::Pattern).Invoke()
            return
        }
        Start-Sleep -Milliseconds 100
    }
    throw "No encuentro el boton $id"
}

# 2) Si hace falta, pasar a modo Cientifica (tiene parentesis y respeta el orden de las operaciones)
function Buscar([string]$id) {
    $cond = New-Object Windows.Automation.PropertyCondition($AE::AutomationIdProperty, $id)
    return $ventana.FindFirst([Windows.Automation.TreeScope]::Descendants, $cond)
}
if ($Cientifica -and -not (Buscar "openParenthesisButton")) {
    Pulsar "TogglePaneButton"
    for ($i = 0; $i -lt 20; $i++) {
        $opcion = Buscar "Scientific"
        if ($opcion) { break }
        Start-Sleep -Milliseconds 100
    }
    if (-not $opcion) { Write-Output "NO_MODO_CIENTIFICO"; exit 1 }
    $opcion.GetCurrentPattern([Windows.Automation.SelectionItemPattern]::Pattern).Select()
    Start-Sleep -Milliseconds 500
}

# 3) Borrar lo que hubiera y pulsar los botones
Pulsar "clearButton"
foreach ($id in $Botones.Split(' ', [StringSplitOptions]::RemoveEmptyEntries)) { Pulsar $id }

# 4) Devolver lo que muestra la pantalla, para comprobarlo
$cond = New-Object Windows.Automation.PropertyCondition($AE::AutomationIdProperty, "CalculatorResults")
$pantalla = $ventana.FindFirst([Windows.Automation.TreeScope]::Descendants, $cond)
Write-Output $pantalla.Current.Name
