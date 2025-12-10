from bs4 import BeautifulSoup

def get_info_from_report(html_report):
    """
    This function extracts the target information from html contents.
    """
    soup_report = BeautifulSoup(html_report, features='html.parser')
    dict_info = {}
    header = soup_report.find('div', class_='abstractContainer').contents[1]
    dict_info['r_Company_Name'] = header.contents[0].strip()
    dict_info['r_Fiscal_Year'] = header.contents[5].replace('\n', '')

    abstract = soup_report.find_all("div", class_="header-left")
    abstract_children = abstract[0].findChildren('h4')

    for item in abstract_children:
        dict_info[f'r_{item.contents[0].strip().replace(" ", "_")}'] = item.contents[1].contents[0].strip()

    percents = soup_report.find('div', id='pie-legend')
    for cat in percents.findChildren('div', class_='pie-legend-row', recursive=False):
        cat_name = cat.find('div', class_='pie-legend-cell pie-legend-label').text.strip().replace('\n', '')
        cat_percent = cat.find('div', class_='pie-legend-cell pie-legend-percent').text.strip().replace('\n', '')

        dict_info[cat_name] = cat_percent

    return (dict_info)


def get_excerpts(html_report):
    """
    This function extracts the excerpts from the html reprots
    """
    soup_report = BeautifulSoup(html_report, features='html.parser')
    tblexcerpts = soup_report.find(id='tblexcerpts')
    excerpts = []
    for tr in tblexcerpts.contents[1].contents[2:]:
        excerpts.append(tr.contents[2].contents[0])
    return excerpts


def extract_num_records(text):
    candidates = []
    for i in text.split(" "):
        try:
            candidates.append(int(i))
        except:
            pass
    return max(candidates)