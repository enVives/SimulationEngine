# GPSS Simulation Engine — Lab Session 02

Motor de simulació GPSS desenvolupat en Python per al **Lab Session 02**. El projecte implementa una simulació per esdeveniments discrets (*Discrete Event Simulation*, DES), amb transaccions, cues, recursos i un rellotge de simulació.

Aquest README descriu l'estat que reflecteix el codi inclòs al repositori. Les funcionalitats que encara no estan connectades al cicle d'execució s'indiquen explícitament com a pendents.

## 1. Objectius

El projecte té com a objectius:

- Interpretar fitxers de models amb sintaxi GPSS.
- Crear i programar transaccions al llarg del temps.
- Gestionar esdeveniments actuals i futurs.
- Simular l'accés exclusiu a recursos compartits.
- Mesurar el comportament de les cues i la utilització dels recursos.
- Registrar l'execució per facilitar la depuració i la verificació.
- Provar el motor amb models de cues i exemples de validació.

## 2. Estructura del projecte

```text
SimulationEngine/
├── engine/
│   ├── blocks/
│   │   ├── advance.py
│   │   ├── block.py
│   │   ├── generate.py
│   │   ├── release.py
│   │   ├── seize.py
│   │   ├── start.py
│   │   ├── terminate.py
│   │   └── transfer.py
│   ├── block.py
│   ├── chain.py
│   ├── core.py
│   ├── queue.py
│   ├── resource.py
│   ├── simulation.py
│   └── transaction.py
├── examples/
│   ├── example1.gpss
│   └── example2.gpss
├── validation/
│   ├── barberShop.gpss
│   ├── inspectionStation.gpss
│   ├── toolCrib.gpss
│   └── widgetAssembly.gpss
├── eventChains.txt
└── README.md
```

### Responsabilitat dels mòduls

| Mòdul | Responsabilitat |
|---|---|
| `core.py` | Nucli de simulació: rellotge, CEC, FEC, generació i execució de transaccions. |
| `transaction.py` | Estat de cada transacció, posició dins del model, prioritat i informació de cues. |
| `resource.py` | Estat d'ocupació del recurs i cua FIFO de transaccions bloquejades. |
| `queue.py` | Contingut de les cues, entrades, sortides, temps d'espera i estadístiques. |
| `chain.py` | Registre dels missatges d'execució al fitxer de traça. |
| `block.py` | Classe base dels blocs genèrics. |
| `blocks/` | Classes específiques per a alguns blocs GPSS. |
| `simulation.py` | Lectura del fitxer GPSS, construcció del model i inici de l'execució. |

## 3. Arquitectura de simulació

### 3.1. Transaccions

La classe `Transaction` representa una entitat que avança pels blocs del model. Emmagatzema:

- Identificador únic.
- Posició del bloc actual i del següent.
- Temps associat a la seva execució.
- Prioritat.
- Posició del bloc `GENERATE` que l'ha creat.
- Temps d'entrada a cada cua.
- Temps d'espera acumulat.

Cada transacció avança pels blocs fins que queda suspesa, bloquejada o arriba a `TERMINATE`.

### 3.2. CEC — Current Events Chain

La CEC està implementada com una cua de prioritat amb `heapq`.

Cada element té la forma conceptual:

```python
(priority, insertion_order, transaction)
```

Les transaccions s'ordenen primer per prioritat numèrica i després per ordre d'inserció. Per tant, una prioritat numèrica més baixa s'executa abans, i les transaccions amb la mateixa prioritat mantenen l'ordre FIFO.

La CEC conté les transaccions preparades per executar-se en el temps actual de simulació.

### 3.3. FEC — Future Events Chain

La FEC també utilitza `heapq`. Cada esdeveniment conté:

```python
(execution_time, insertion_order, event_type, transaction)
```

Els esdeveniments s'ordenen pel temps d'execució. El comptador d'inserció resol els empats i evita comparar directament objectes `Transaction`.

Quan la CEC queda buida, el motor avança el rellotge fins al temps del primer esdeveniment de la FEC. A continuació, incorpora a la CEC tots els esdeveniments amb temps menor o igual al temps actual.

Quan es processa un esdeveniment de tipus `GENERATE`, el motor programa la següent arribada del mateix generador, sempre que no s'hagi assolit el límit de generacions.

### 3.4. Cicle d'execució d'una transacció

El mètode `run_transaction()` executa consecutivament els blocs del model. En la implementació actual, una transacció s'atura principalment en aquests casos:

- `ADVANCE`: calcula un retard aleatori, avança el seu punter i programa la reactivació a la FEC.
- `SEIZE`: si el recurs està ocupat, la transacció queda a la cua d'espera del recurs i conserva la posició del bloc `SEIZE`.
- `TERMINATE`: la transacció finalitza i, si el bloc té un operand, decrementa el comptador de terminació.

Quan s'executa `RELEASE` i hi ha una transacció esperant, el recurs es transfereix directament a la primera transacció de la cua. Aquesta transacció avança més enllà del bloc `SEIZE` i torna a la CEC.

## 4. Parser i format dels models

El programa principal `engine/simulation.py` llegeix un fitxer `.gpss` línia per línia. El parser:

1. Elimina els comentaris que comencen amb `;`.
2. Ignora les línies buides.
3. Detecta etiquetes escrites amb `:`.
4. Separa l'operació dels seus paràmetres.
5. Construeix els objectes de bloc corresponents.
6. Separa els blocs del model dels blocs de control a partir de `START`.
7. Desa les posicions dels generadors i les etiquetes.

El model actiu es selecciona actualment mitjançant la variable `EXAMPLE` de `simulation.py`.

### 4.1. Paràmetres de `GENERATE`

La classe `GenerateBlock` emmagatzema els cinc paràmetres:

| Paràmetre | Interpretació al projecte |
|---|---|
| A | Interval mitjà entre generacions. |
| B | Variació uniforme al voltant d'A. |
| C | Temps de la primera generació. |
| D | Nombre màxim de transaccions generades. |
| E | Prioritat de les transaccions generades. |

Les generacions posteriors utilitzen:

```python
random.uniform(A - B, A + B)
```

El parser assigna habitualment `A / 2` a C quan C no s'especifica i A està definit. El primer esdeveniment s'agenda al temps C; les generacions posteriors es calculen a partir del temps actual.

**Detall important:** en el codi actual, un `GENERATE 480` sense C explícit es programa inicialment a 240, no a 480, perquè el parser aplica el valor per defecte `A / 2`. Per tant, el comentari de `barberShop.gpss` que indica que el temporitzador arriba al minut 480 no coincideix amb el comportament actual del parser. Si es vol que el primer esdeveniment sigui al temps 480, cal especificar C explícitament o revisar el valor per defecte.

### 4.2. `ADVANCE`

`ADVANCE A,B` calcula un retard uniforme entre `A-B` i `A+B`. La transacció s'agenda a la FEC al temps actual més aquest retard.

## 5. Primitives: estat d'implementació

La taula diferencia entre les operacions que el nucli executa específicament i les que només es reconeixen o es parsegen.

| Primitiva | Estat al codi actual | Comportament |
|---|---|---|
| `GENERATE` | Implementada | Programa la primera transacció i les arribades següents, respectant D i E. |
| `QUEUE` | Implementada | Actualitza les estadístiques de la cua i desa el temps d'entrada de la transacció. |
| `DEPART` | Implementada | Actualitza la cua, calcula el temps d'espera i elimina el registre d'entrada de la transacció. |
| `SEIZE` | Implementada | Adquireix el recurs si està lliure; altrament, bloqueja la transacció. |
| `RELEASE` | Implementada | Tanca l'interval d'ocupació i transfereix el recurs a una transacció en espera, si n'hi ha. |
| `ADVANCE` | Implementada | Suspèn la transacció i programa la seva reactivació a la FEC. |
| `TERMINATE` | Implementada | Finalitza la transacció i decrementa el comptador si s'indica un operand. |
| `TRANSFER` | Parcial / pendent d'integració | El parser crea un `TransferBlock`, però `run_transaction()` no executa el salt ni consulta `getDestination()`. |
| `ENTER` / `LEAVE` | No implementades | Actualment es tracten com a blocs genèrics i només avancen el punter; no gestionen capacitat de magatzem. |
| `START` | Parcial | El parser crea un `StartBlock` i `run()` l'utilitza per inicialitzar el comptador. La gestió de rèpliques no és fiable encara. |
| `CLEAR` | Parcial | Es reconeix al control, però el mètode actual no reinicialitza tots els recursos, cues i estadístiques. |
| `END` | Reconeixement de control | Atura el processament dels blocs de control. |

## 6. Gestió de recursos

La classe `Resource` representa un recurs de capacitat unitària.

Manté:

- Nom del recurs.
- Indicador d'ocupació (`busy`).
- Cua FIFO de transaccions bloquejades (`deque`).
- Nombre d'entrades comptabilitzades.
- Temps total d'ocupació acumulat.
- Instant en què va començar l'interval d'ocupació actual (`busy_since`).

### Funcionament de `SEIZE`

- Si el recurs està lliure, s'ocupa i es registra l'instant d'inici.
- Si està ocupat, la transacció s'afegeix a `waiting_queue` i queda bloquejada al bloc `SEIZE`.

### Funcionament de `RELEASE`

- S'acumula el temps transcorregut des de `busy_since`.
- Si hi ha transaccions esperant, la primera rep directament el recurs i comença un nou interval d'ocupació.
- Si no hi ha ningú esperant, el recurs passa a estar lliure.

La transferència directa evita una alliberació intermèdia del recurs quan hi ha una transacció bloquejada.

**Limitació estadística detectada:** `Resource.entries` s'incrementa a `seize()`, però no quan `release()` transfereix directament el recurs a una transacció en espera. Per això, el recompte d'entrades pot quedar per sota del nombre real d'inicis de servei en models amb bloquejos. Cal incrementar el comptador també en el cas de transferència.

## 7. Gestió de cues

La classe `Queue` manté:

- `content`: nombre actual de transaccions a la cua.
- `max_content`: contingut màxim observat.
- `total_entries`: nombre total d'entrades.
- `zero_entries`: entrades produïdes quan el contingut previ era zero.
- `total_waiting_time`: suma dels temps d'espera de les transaccions que ja han executat `DEPART`.
- `area`: integral del contingut de la cua al llarg del temps.
- `last_update`: últim instant en què s'ha actualitzat l'àrea.

Abans de modificar el contingut, `update_area()` acumula:

```text
area += content * (current_time - last_update)
```

Això permet calcular el contingut mitjà:

```text
Average content = area / simulation_time
```

### Interpretació de `Zero entries`

`zero_entries` es compta a `enter()` abans d'incrementar `content`. Per tant, indica que la cua estava buida just abans de l'entrada.

Això no significa necessàriament que la transacció no hagi d'esperar: el recurs pot estar ocupat encara que no hi hagi cap altra transacció esperant a la cua.

### Limitació de les estadístiques de temps

El codi actual calcula `avg_nonzero_time` dividint el temps total d'espera de totes les sortides pel nombre d'entrades que no han trobat la cua buida. El numerador no està separat per tipus d'entrada, de manera que aquesta mitjana condicional no és correcta quan hi ha tant entrades amb cua buida com entrades amb cua no buida. Per calcular-la correctament cal acumular el temps d'espera en comptadors separats.

Les transaccions que encara són a la cua quan s'atura la simulació contribueixen a l'àrea de la cua fins al temps final, però no al `total_waiting_time`, ja que encara no han executat `DEPART`.

## 8. Estadístiques disponibles

En acabar `execute()`, `print_statistics()` mostra les estadístiques dels recursos i les cues.

### 8.1. Facilities

| Camp | Significat |
|---|---|
| `Avg. utilization` | Percentatge del temps de simulació durant el qual el recurs ha estat ocupat. |
| `Entries` | Nombre d'entrades comptabilitzades pel recurs. |
| `Avg. time/Trans.` | Temps ocupat dividit pel nombre d'entrades comptabilitzades. |
| `Available` | Indica si el recurs està lliure al final de la simulació. |

El temps d'ocupació inclou l'interval que continua obert al final de la simulació. Tanmateix, el recompte d'entrades té la limitació descrita a l'apartat de recursos quan hi ha transferències directes.

### 8.2. Queues

| Camp | Significat |
|---|---|
| `Maximum content` | Màxim nombre de transaccions simultànies a la cua. |
| `Average content` | Àrea sota la corba del contingut dividida pel temps de simulació. |
| `Total entries` | Nombre d'entrades a la cua. |
| `Zero entries` | Entrades que han trobat el contingut de la cua a zero. |
| `Percent zeros` | Percentatge d'entrades amb contingut previ zero. |
| `Avg. time/Trans.` | Temps total d'espera de les transaccions que han sortit dividit pel total d'entrades. |
| `$ Avg. time/Trans.` | Càlcul condicional que actualment necessita corregir-se perquè el numerador inclou tots els temps d'espera. |
| `Current content` | Nombre de transaccions que continuen a la cua al final. |

## 9. Registre d'esdeveniments

La classe `EventChains` escriu els missatges d'execució al fitxer:

```text
eventChains.txt
```

El fitxer es crea o es buida quan s'inicialitza `EventChains`. Cada crida a `addEvent()` afegeix immediatament una línia al fitxer.

La traça actual registra missatges com ara:

- Inici i final de l'execució.
- Transaccions que passen de la FEC a la CEC.
- Transaccions seleccionades per executar-se i la seva prioritat.
- Execució d'operacions.
- Entrada i sortida de cues.
- Bloquejos a recursos.
- Transferències de recursos.
- Programació de reactivacions.
- Finalització de transaccions.

La implementació actual desa missatges textuals; no genera encara una taula estructurada amb snapshots complets de la CEC i la FEC ni un número de pas i temps per a cada línia.

## 10. Models inclosos

### 10.1. Exemples

#### `examples/example1.gpss`

```text
GENERATE 3,1
QUEUE STORE
ENTER LATHE
DEPART STORE
ADVANCE 3
LEAVE LATHE
TERMINATE 1

START 4
```

Aquest exemple representa un sistema amb una cua i un magatzem (`STORAGE`) anomenat `LATHE`. **No és executable correctament amb la implementació actual**, perquè `ENTER` i `LEAVE` encara no gestionen el magatzem: es tracten com a blocs genèrics.

#### `examples/example2.gpss`

```text
GENERATE 3,1
QUEUE STORE
SEIZE LATHE
DEPART STORE
ADVANCE 5
RELEASE LATHE
TERMINATE 1
```

Aquest exemple exercita la generació, la cua, l'adquisició i alliberament d'un recurs, el temps de servei i la terminació.

### 10.2. Models de validació

El directori `validation/` conté quatre models:

| Fitxer | Escenari | Estat respecte del motor actual |
|---|---|---|
| `barberShop.gpss` | Barberia amb un servidor, cua i temporitzador. | Utilitza les primitives principals implementades. |
| `inspectionStation.gpss` | Inspecció, ajust i retorn a inspecció. | Requereix `ENTER`, `LEAVE` i `TRANSFER`, encara no integrats. |
| `toolCrib.gpss` | Dos tipus de mecànics amb prioritats diferents i un recurs compartit. | Utilitza `SEIZE`/`RELEASE`, `GENERATE` amb E i un temporitzador. |
| `widgetAssembly.gpss` | Diversos assembladors, ús d'un forn i diverses execucions. | Requereix salts `TRANSFER` i una gestió completa de `CLEAR` i rèpliques. |

Els fitxers són models de prova i referència; la seva presència no implica que totes les instruccions que contenen estiguin implementades.

## 11. Experiments i resultats observats

Els resultats d'una simulació amb valors aleatoris poden canviar entre execucions. Les xifres següents són resultats d'una execució concreta i no valors garantits.

### Experiment 1 — Generació i avançament de transaccions

**Objectiu:** comprovar `GENERATE`, `ADVANCE`, CEC i FEC.

Configuració utilitzada en les primeres proves:

- Interval mitjà de generació: 3 unitats de temps.
- Variació: ±1.
- Límit de generacions: 4 transaccions.
- Temps d'avançament: 3 unitats de temps.

La traça permet comprovar la programació d'arribades i reactivacions, així com els salts del rellotge quan la CEC queda buida.

### Experiment 2 — Recurs compartit `LATHE`

**Model:**

```text
GENERATE 3,1
QUEUE STORE
SEIZE LATHE
DEPART STORE
ADVANCE 5
RELEASE LATHE
TERMINATE 1
```

**Configuració:**

- Recurs: `LATHE`.
- Cua: `STORE`.
- Arribades: `GENERATE 3,1`.
- Servei: `ADVANCE 5`.
- Terminació: `START 4`.

En una execució de prova es van observar aquests temps d'espera:

| Transacció | Temps d'espera |
|---|---:|
| T1 | 0 |
| T2 | 3 |
| T3 | 5 |
| T4 | 7 |

La mitjana d'aquests quatre valors és de **3,75 unitats de temps**.

Aquesta prova serveix per observar el bloqueig a `SEIZE` i el traspàs del recurs a la primera transacció en espera.

### Experiment 3 — Barberia

**Fitxer:** `validation/barberShop.gpss`

```text
GENERATE 18,6
QUEUE Line
SEIZE Barber
DEPART Line
ADVANCE 16,4
RELEASE Barber
TERMINATE

GENERATE 480
TERMINATE 1

START 1
END
```

**Configuració:**

- Temps entre arribades: uniforme entre 12 i 24 unitats.
- Temps de servei: uniforme entre 12 i 20 unitats.
- Recurs: `Barber`.
- Cua: `Line`.
- Temporitzador amb `GENERATE 480`.
- Comptador de terminació: `START 1`.

**Resultats registrats en una execució anterior:**

| Estadística | Resultat |
|---|---:|
| Entrades a `Line` | 13 |
| Contingut màxim de la cua | 1 |
| Contingut mitjà | 0,031 |
| Temps mitjà d'espera reportat | 0,558 |
| Entrades amb cua buida | 13 (100%) |
| Utilització del barber | 78,51% |
| Contingut de la cua al final | 1 |
| Estat del barber al final | Ocupat |

La interpretació de les 13 entrades amb cua buida és que cada client va trobar `Line` sense altres clients esperant en el moment d'entrar. Això és compatible amb temps d'espera positius: el barber pot estar ocupat encara que la cua estigui buida.

**Nota sobre el temporitzador:** amb el valor per defecte actual del parser, `GENERATE 480` programa la primera transacció al temps 240 (`C=A/2`). Per tant, la traça del codi actual no correspon a un temporitzador al minut 480, malgrat el comentari del fitxer. Els resultats anteriors corresponen a la traça que va acabar al temps 240.

## 12. Execució

El punt d'entrada és:

```text
engine/simulation.py
```

Aquest fitxer conté la variable:

```python
EXAMPLE = "barberShop"
```

Per executar un altre model, cal canviar el valor perquè coincideixi amb el nom del fitxer `.gpss` que es vol carregar, sense l'extensió.

Des de la carpeta del projecte, l'execució s'ha de fer amb el directori de treball i les rutes d'importació adequats al projecte. El codi actual utilitza imports com `from core import Core` i obre `validation/<EXAMPLE>.gpss` amb una ruta relativa al directori de treball; per això, executar-lo des d'un directori diferent pot provocar errors de mòdul o de fitxer.

En iniciar-se, el programa llegeix el model, crea els blocs i recursos, construeix el `Core` i crida `run()`. La traça s'escriu a `eventChains.txt` i les estadístiques es mostren per consola.

## 13. Limitacions conegudes i feina pendent

La revisió del codi actual identifica els punts següents com a prioritats de desenvolupament:

1. **Integrar `TRANSFER` al motor.** La classe i el parser existeixen, però `run_transaction()` no fa salts a etiquetes ni aplica les probabilitats.
2. **Implementar `ENTER` i `LEAVE`.** Cal una classe `Storage` amb capacitat, ocupació i cua de transaccions que esperen espai.
3. **Corregir el comptador de recursos.** Cal comptar cada transacció que rep el recurs, incloses les transferències directes a partir de `RELEASE`.
4. **Separar les estadístiques de temps de cua.** Cal acumular per separat el temps d'espera de les entrades que troben la cua buida i les que la troben ocupada, per calcular correctament `$ Avg. time/Trans.`.
5. **Revisar el cicle `START`/`CLEAR`.** `run()` torna a cridar `execute()` mentre el comptador sigui positiu, però `execute()` torna a inicialitzar els generadors. Això pot tornar a programar esdeveniments i no constitueix encara una implementació robusta de rèpliques. A més, `clear()` no reinicialitza actualment tots els recursos, cues, estadístiques i la traça.
6. **Revisar els valors per defecte de `GENERATE`.** El parser calcula C amb `p[0] / 2`; si A no està especificat (per exemple, `GENERATE ,,,4`), aquesta expressió pot provocar un error perquè `p[0]` és `None`.
7. **Validar els paràmetres temporals.** Cal evitar intervals negatius quan `B > A` i definir explícitament el comportament dels paràmetres omesos.
8. **Afegir llavors aleatòries configurables.** Actualment s'utilitza el generador global `random`, sense una llavor configurada des del model o la línia d'ordres. Això dificulta reproduir exactament una execució.
9. **Millorar el registre.** Es pot afegir un número de pas, el temps de simulació i snapshots de CEC/FEC a cada esdeveniment.
10. **Fer el parser més robust.** Cal validar el nombre de paràmetres, les etiquetes, les operacions desconegudes i els operands abans d'iniciar la simulació.
11. **Afegir proves automatitzades.** Calen proves unitàries per a cada primitiva i proves d'integració per als models complets.
12. **Completar la validació estadística.** Es poden comparar múltiples rèpliques amb implementacions GPSS de referència i, quan correspongui, amb resultats teòrics de models com M/M/1 o M/M/1/K.

## 14. Referències

- [gpss.py](https://martendo.github.io/gpss.py/web) — Implementació GPSS de referència indicada al material del laboratori.
- [JGPSS](https://github.com/PolyhedraTech/JGPSS) — Implementació GPSS en Java.
- Material docent del **Lab Session 02**.


## 15. Estadístiques i validació del generador aleatori

El motor incorpora estadístiques per analitzar el comportament dels recursos i de les cues durant una simulació. Aquestes dades es calculen al final de l'execució mitjançant `Core.print_statistics()` i es mostren per consola.

### 15.1. Estadístiques dels recursos (`FACILITIES`)

Per a cada recurs (`Resource`) es recullen les mètriques següents:

- **Utilització mitjana (`utilization`):** percentatge del temps de simulació durant el qual el recurs ha estat ocupat. Si el recurs continua ocupat al final, també s'hi compta el temps des de l'inici de l'últim període d'ocupació fins al temps final de simulació.
- **Nombre d'entrades (`entries`):** nombre de vegades que s'ha iniciat l'ocupació del recurs.
- **Temps mitjà per transacció (`avg_time`):** temps total d'ocupació dividit pel nombre d'entrades.
- **Disponibilitat (`available`):** indica si el recurs està lliure al final de la simulació.

Les mètriques es calculen a `Resource.get_statistics(simulation_time)` i es mostren agrupades sota l'apartat `FACILITIES`.

### 15.2. Estadístiques de les cues (`QUEUES`)

La classe `Queue` manté els comptadors i acumuladors necessaris per obtenir:

- **Contingut màxim (`max_content`):** nombre màxim de transaccions que hi ha hagut simultàniament a la cua.
- **Contingut mitjà (`average_content`):** mitjana temporal del nombre de transaccions a la cua. Es calcula dividint l'àrea sota la corba del contingut de la cua al llarg del temps pel temps total de simulació.
- **Entrades totals (`total_entries`):** nombre de transaccions que han entrat a la cua.
- **Entrades amb cua buida (`zero_entries`):** nombre d'entrades que s'han produït quan el contingut de la cua abans de l'entrada era zero.
- **Percentatge d'entrades amb cua buida (`percent_zeros`):** proporció d'entrades amb cua buida respecte del total d'entrades.
- **Temps mitjà d'espera (`avg_time`):** temps d'espera acumulat dividit pel nombre total d'entrades.
- **Temps mitjà d'espera de les entrades amb cua no buida (`avg_nonzero_time`):** temps d'espera acumulat de les transaccions que van trobar la cua ocupada, dividit pel nombre d'aquestes entrades.
- **Contingut actual (`current_content`):** nombre de transaccions que encara hi ha a la cua al final de la simulació.

Per calcular el contingut mitjà, `Queue.update_area()` acumula l'àrea sota la funció de contingut de la cua entre dos instants d'actualització. Els mètodes `enter()` i `depart()` actualitzen aquesta àrea abans de modificar el contingut.

### 15.3. Generador de nombres aleatoris

El fitxer `engine/random_generator.py` implementa un generador congruencial lineal (`LCG`). A cada crida a `random()`, l'estat s'actualitza segons:

```python
state = (a * state + c) % m
```

El valor generat es normalitza a l'interval `[0, 1)`. El mètode `uniform(low, high)` transforma aquest valor per obtenir nombres dins l'interval indicat.

La classe `RandomStreams` agrupa diversos generadors independents. Per defecte, crea quatre streams amb llavors separades per increments de 1000 a partir de la llavor inicial. Això permet utilitzar seqüències diferents per a diferents processos aleatoris de la simulació. El mètode `reset()` reinicialitza tots els streams a les seves llavors inicials.

### 15.4. Prova de Chi-quadrat de la uniformitat

El fitxer `engine/random_tests.py` conté la funció `chi_square_uniform(numbers, bins=10)`, que aplica una prova de bondat d'ajust Chi-quadrat per comprovar si una mostra de nombres és compatible amb una distribució uniforme a `[0, 1)`.

El procediment és el següent:

1. Divideix l'interval `[0, 1)` en 10 intervals de la mateixa amplada (configuració utilitzada a `simulation.py`).
2. Compta quants nombres de la mostra cauen dins cada interval.
3. Calcula la freqüència esperada, que és la mida de la mostra dividida pel nombre d'intervals.
4. Calcula l'estadístic Chi-quadrat:

   \[
   \chi^2 = \sum_{i=1}^{k} \frac{(O_i-E_i)^2}{E_i}
   \]

   on \(O_i\) és la freqüència observada i \(E_i\) la freqüència esperada de l'interval \(i\).
5. Retorna les freqüències observades i esperades, l'estadístic i els graus de llibertat (`bins - 1`).

La funció també comprova que tots els nombres de la mostra pertanyin a `[0, 1)`; si no és així, genera un `ValueError`.

A `engine/simulation.py` s'executa la prova per als streams 0 i 1. Per a cada stream:

- Es reinicialitzen els streams.
- Es generen 10.000 nombres aleatoris.
- S'aplica la prova amb 10 intervals.
- Es calcula el p-value amb la distribució Chi-quadrat (`scipy.stats.chi2.sf`).
- Es compara el p-value amb el nivell de significació de 0,05.

La hipòtesi nul·la \(H_0\) és que la mostra és compatible amb una distribució uniforme. Si el p-value és inferior a 0,05, es rebutja \(H_0\); en cas contrari, no es rebutja \(H_0\). No rebutjar la hipòtesi nul·la no demostra que el generador sigui perfectament uniforme, sinó que la prova no ha detectat evidència suficient per rebutjar-la.

### 15.5. Rèpliques de simulació

`simulation.py` també conté el paràmetre `REPLICATION`, que controla el nombre de rèpliques addicionals. Per a cada rèplica es crea una còpia del model i un nou `RandomStreams` amb una llavor diferent (`12345 + replication`), amb l'objectiu de disposar de seqüències aleatòries reproduïbles i separades entre rèpliques.

Actualment, `REPLICATION` està inicialitzat a `0`; per tant, el bucle de rèpliques no s'executa per defecte. La prova Chi-quadrat dels streams 0 i 1 sí que s'executa després de la primera simulació.
