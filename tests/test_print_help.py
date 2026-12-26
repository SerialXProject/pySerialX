import pytest

from pySerialX.serialx_communication import SerialXCommunication

def var(name="x", type_="int", value=1, can_set=True, is_virtual=False):
    return {"name": name, "type": type_, "value": value,
            "can_set": can_set, "is_virtual": is_virtual}


@pytest.fixture
def run(capsys):
    def _run(variables=(), functions=(), use_values=False):
        result = {"variables": list(variables), "functions": list(functions)}
        # self non viene usato, quindi non serve istanziare la classe
        SerialXCommunication._print_help(None, result, use_values=use_values)
        out = capsys.readouterr().out
        print(out)
        return out.splitlines()
    return _run


def table(lines):
    """Righe della tabella: intestazione, separatore e dati."""
    start = lines.index("Variables available:") + 1
    end = lines.index("Funzioni disponibili:") - 1
    return lines[start:end]


def cells(line):
    return [c.strip() for c in line.split("|")]


@pytest.mark.parametrize("use_values, headers", [
    (False, ["Name", "Type", "CanSet"]),
    (True, ["Name", "Type", "Value", "CanSet"]),
])
def test_intestazioni_senza_variabili(run, use_values, headers):
    lines = table(run(use_values=use_values))
    assert len(lines) == 2
    assert cells(lines[0]) == headers


def test_colonne_allineate_con_valori_lunghi(run):
    variables = [var(), var("n" * 40, "t" * 20, "v" * 60)]
    lines = table(run(variables, use_values=True))

    def separatori(line):
        return [i for i, c in enumerate(line) if c in "|+"]

    assert all(separatori(l) == separatori(lines[0]) for l in lines)
    assert cells(lines[3])[:3] == ["n" * 40, "t" * 20, "v" * 60]


def test_value_nascosto_di_default(run):
    lines = table(run([var(value="segreto")]))
    assert "segreto" not in "\n".join(lines)


@pytest.mark.parametrize("is_virtual, atteso", [
    (True, "False (isVirtual)"),
    (False, "True"),
])
def test_etichetta_virtual(run, is_virtual, atteso):
    lines = table(run([var(is_virtual=is_virtual)]))
    assert cells(lines[2])[-1] == atteso


def test_valore_none(run):
    lines = table(run([var(value=None)], use_values=True))
    assert cells(lines[2])[2] == "None"


def test_righe_non_riconosciute_dopo_la_tabella(run):
    bad = {"unrecognized": True, "raw": "???"}
    lines = table(run([bad, var()]))
    assert cells(lines[2])[0] == "x"
    assert lines[3] == "Line not recognized: ???"


def test_funzioni(run):
    lines = run(functions=["foo()", "bar()"])
    assert lines[-2:] == ["foo()", "bar()"]