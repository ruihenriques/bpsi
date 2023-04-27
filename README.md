# BPPSI

### Requirements:

Python 3+

Package dependencies:
* *psycopg2*
* *pandas*
* *dash* (including *flask*)
* *folium*
* *unittest*
* *plotly* (including *matplotlib*)

Optional packages:
- *geopandas* and *shapely* for some map facilities
- *seaborn* for specific visualization facilities
- *tabulate* for formatting tables


You can install them by:
* creating a new environment (e.g. bpsienv)
* running:

```
$ conda create --name bpsienv
$ activate bpsienv
$ <install packages here, preferably via conda>
$ deactivate
```

---

## Installation notes

**1)** create a folder for the project (e.g. bpsi)
**2)** download or clone the code under the project directory

```
bpsi
- bpsi
-- database
-- gui
-- ...
```

**3)** include the shared folder containing the data under the project directory

```
bpsi
- bpsi
- data
-- Contactos
-- Dominio
-- Prescricao_Dispensa
-- Zonamento
- results
```

**4)** Open the project:
* import the project into a Python IDE (such as PyCharm or Eclipse/PyDev) 
* identify whether there is any package lacking, and import them

**5)** If you want to run the project locally:
* install postgresql (or mysql) in your PC and create a database for the BPSI project (e.g. bpsidb)
* guarantee that the necessary rights for reading and writing tables in this database are granted
* parameterize the python file bpsi/database/db_connection.py with the credentials to access the created database

**6)** To create the relational database from the data folder:
* open bpsi.db_*.py files and run them (note: some data sources are quickly deployed while others may take several minutes given their large size)

---

**You are now ready to go!**
* you can open the graphical user interface by running bpsi.gui.main.py and pasting the outputted link in your browser
* you can collect data statistics and generate visualizations by running files in bpsi.reports
* you can extend the provided code with your contributions

---

Please report any encountered errors and questions to rmch@campus.ul.pt

*Enjoy*
