## Introduction
This project extracts and organizes sustainability disclosure reports for FT Global 500, Russell 3000, and S&P 500 companies from the [Ceres](https://tools.ceres.org/) platform.

## Installation

1. Install google [Chrome](https://www.google.com/chrome/) and corresponding version of [chromedriver](https://chromedriver.chromium.org/downloads).

2. Install Python and other necessary packages.
    1. Install [Anaconda Python 3.x version](https://www.anaconda.com/distribution/)
    2. After the installation of Anaconda, use it to create the working environment from the _environment.yml_ file which includs the list of required packages:
        ```
        > cd path/to/SECDataExtracter
        > conda environment create -f environment.yml
        ```
        > The first line is to change directory to the SECData folder, the second line is to create a python environment including the required packages.
                                               
        The main packages include:
        1. selenium (to simulate the operations on web browser)
        2. beautifulsoup4 (to parse html contents)
        3. pandas (to organize the results)

## Usage
1. In the file _extractData.py_:
    1. change the variable _years_of_filing_ to the target year or years.
    2. change _indices_stock_ to the target stock index or indices.
    3. change _webdriver_path_ to the path of the installed chromedriver.

2. Activate the working environment and run the program:
    ```
    > conda activate SECData
    > python extractData.py
    ```
   > * In the first time to use this tool, the website might asks to log in, please register an account and log in, then restart the program.
   > * If any error occurs during the running of the program (it happens sometimes because of internet disconnection, or the website may prevent user from frequently extracting information), just restart the program and it will automatically skip the parsed companies.
                                                                 
3. The results will be in _results_ folder: the statistics will be saved in Excel files which are named in the format of _stockindex_year.xlsx_. The reports will be saved in the folders which are named by years.