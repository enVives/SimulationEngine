# GPSS Simulation Engine — Lab Session 02

## 1. Descripció del projecte

Aquest projecte consisteix en el desenvolupament d'un motor de simulació GPSS propi, implementat en Python, com a part del Lab Session 02.

L'objectiu és simular sistemes de cues mitjançant transaccions, recursos i esdeveniments, utilitzant una simulació basada en esdeveniments discrets (*Discrete Event Simulation*).

El motor implementa les estructures principals de GPSS i permet executar models de simulació, gestionar recursos compartits i registrar l'evolució de les transaccions.

## 2. Arquitectura del motor

El motor s'ha desenvolupat amb les següents classes i estructures:

- **Engine:** controla l'execució de la simulació, el rellotge i les estructures d'esdeveniments.
- **Transaction:** representa una entitat que circula pel model i manté informació sobre el seu identificador, bloc actual i temps.
- **Resource:** representa un recurs compartit, com ara una màquina, i gestiona les transaccions que esperen per utilitzar-lo.
- **EventsChain:** registra els esdeveniments de la simulació en un fitxer de text.

### Estructures principals

**CEC — Current Events Chain**

Implementada amb `collections.deque`. Conté les transaccions que poden executar-se en el temps actual de simulació.

**FEC — Future Events Chain**

Implementada amb `heapq`. Conté els esdeveniments futurs, ordenats segons el seu temps d'execució.

Quan la CEC queda buida, el motor avança el rellotge fins al següent esdeveniment de la FEC i activa les transaccions corresponents.

### Process Interaction

Quan una transacció entra a la CEC, executa els blocs del model consecutivament fins que:

- Arriba a un bloc `ADVANCE` i queda programada per a un temps futur.
- Arriba a un `SEIZE` i el recurs està ocupat, de manera que queda bloquejada.
- Arriba a `TERMINATE` i abandona la simulació.

Quan un recurs s'allibera, pot transferir-se directament a la següent transacció de la seva cua d'espera.

## 3. Primitives GPSS implementades

| Primitiva | Funcionalitat |
|---|---|
| `GENERATE` | Genera noves transaccions segons els intervals definits. |
| `QUEUE` | Registra l'entrada d'una transacció a una cua. |
| `DEPART` | Registra la sortida d'una transacció de la cua. |
| `SEIZE` | Intenta adquirir un recurs. Si està ocupat, la transacció espera. |
| `RELEASE` | Allibera un recurs o el transfereix a una transacció en espera. |
| `ADVANCE` | Suspèn temporalment una transacció i la programa a la FEC. |
| `TERMINATE` | Elimina una transacció i actualitza el comptador de terminació. |

## 4. Registre d'esdeveniments

El motor genera un registre detallat de l'execució al fitxer:

`eventChains.txt`

Aquest fitxer conté informació sobre:

- Número de pas de simulació.
- Temps actual.
- Contingut de la CEC.
- Contingut de la FEC.
- Operacions executades.
- Transaccions que esperen per obtenir un recurs.
- Transferències de recursos entre transaccions.

Aquest registre permet seguir l'evolució de la simulació i facilitar-ne la depuració i validació.

## 5. Experiments realitzats

### Experiment 1 — Generació i avançament de transaccions

**Objectiu:** comprovar el funcionament de `GENERATE` i `ADVANCE`, així com la gestió de la CEC i la FEC.

**Configuració:**

- Interval mitjà de generació: 3 unitats de temps.
- Variació: ±1.
- Nombre màxim de transaccions: 4.
- Temps d'avançament: 3 unitats de temps (en les primeres proves).

**Com executar-lo:**

1. Configurar el bloc `GENERATE` amb els paràmetres indicats.
2. Configurar el bloc `ADVANCE`.
3. Establir el límit de quatre transaccions.
4. Executar el fitxer principal del motor.
5. Consultar `eventChains.txt` per comprovar els temps d'arribada i reactivació.

### Experiment 2 — Gestió de recursos i bloqueig de transaccions

**Objectiu:** comprovar que `SEIZE` i `RELEASE` gestionen correctament un recurs compartit.

**Model utilitzat:**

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
- Interval mitjà d'arribada: 3 unitats de temps.
- Variació de l'arribada: ±1.
- Temps de servei: 5 unitats de temps.
- Nombre de transaccions: 4.
- Comptador inicial de terminació: `START 4`.

**Com executar-lo:**

1. Definir el recurs `LATHE`.
2. Introduir el model GPSS anterior en el sistema.
3. Configurar el comptador de terminació a 4.
4. Executar la simulació.
5. Consultar `eventChains.txt`.

**Resultats observats:**

Les transaccions que arriben mentre `LATHE` està ocupat queden bloquejades a `SEIZE`. Quan el recurs s'allibera, es transfereix a la primera transacció de la cua d'espera.

En una de les execucions es van observar els temps d'espera següents:

| Transacció | Temps d'espera |
|---|---:|
| T1 | 0 |
| T2 | 3 |
| T3 | 5 |
| T4 | 7 |

El temps mitjà d'espera d'aquesta execució és de 3,75 unitats de temps