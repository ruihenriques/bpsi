# BPPSI

### Requirements:

Python 3+

Package dependencies:
- *pandas* and *psycopg2*
- *dash* (including *flask*) and *folium*
- *plotly* (including *matplotlib*)
- *unittest*

Optional packages:
- *geopandas* and *shapely* for some map facilities
- *seaborn* for specific visualization facilities
- *tabulate* for formatting tables

You can install them by:
- Creating a new environment (e.g. bpsienv)
- Installing the packages in the `requirements.txt` file
    - Anaconda:
    ```
    $ conda create --name bpsienv
    $ activate bpsienv
    $ conda install -n bpsienv requirements.txt
    $ (???)
    $ deactivate
    ```
    
    - Python venv:
    ```
    $ python -m venv bpsienv
    $ source bpsienv/bin/activate
    $ pip install -r requirements.txt
    $ pip install -e .
    $ deactivate
    ```

---

## Installation notes

**1)** Create a folder for the project (e.g. bpsi)
**2)** Download or clone the code under the project directory

```
bpsi
- bpsi
-- database
-- gui
-- ...
```

**3)** Include the shared folder containing the data under the project directory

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
* Import the project into a Python IDE (such as PyCharm or Eclipse/PyDev) 
* Identify whether there is any package lacking, and import them

**5)** If you want to run the project locally:
* Install PostgreSQL (or MySQL) in your PC and create a database for the BPSI project (e.g. `bpsi`)
* Guarantee that the necessary rights for reading and writing tables in this database are granted

**6)** Copy the `.env.example` file into a new one named `.env` and populate it with the credentials used to create the database.

**7)** To create the relational database from the data folder:
* Open bpsi.db_*.py files and run them (note: some data sources are quickly deployed while others may take several minutes given their large size)

---

**You are now ready to go!**
- You can open the graphical user interface by running bpsi.gui.main.py and pasting the outputted link in your browser
- You can collect data statistics and generate visualizations by running files in bpsi.reports
- You can extend the provided code with your contributions

*Enjoy!*
