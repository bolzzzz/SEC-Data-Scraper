# %%
# the target years and stock indices
years_of_filing = [2009, 2010, 2011, 2012, 2013, 2014, 2015, 2016, 2017, 2018, 2019]
indices_stock = ['S&P 500', 'Russell 3000', 'FT Global 500']

# path to the chromedriver
webdriver_path = r'C:\Users\c3288930\AppData\Local\Continuum\anaconda3\pkgs\python-chromedriver-binary-77.0.3865.40.0-py37_0\Lib\site-packages\chromedriver_binary\chromedriver.exe'

# %%
import time
from selenium import webdriver
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from bs4 import BeautifulSoup
from selenium.webdriver.support.ui import Select
from selenium.webdriver.common.by import By
import pandas as pd
import os
from selenium.webdriver.chrome.options import Options
import random
from collections import Counter
from components import *

# %%
# start web page

chrome_options = Options()
chrome_options.add_argument("user-data-dir=selenium")

driver = webdriver.Chrome(executable_path=webdriver_path, options=chrome_options)

driver.get("https://tools.ceres.org/resources/tools/sec-sustainability-disclosure/")

time.sleep(10)
print('done')

# %%
years_of_filing = [str(i) for i in years_of_filing]

comp_pre_stock_index = driver.find_element_by_id('companyList')
for stock_index in indices_stock:
    print('==============================')
    print(f'select stock index: {stock_index}')
    s_stock_index = Select(driver.find_element_by_id('searchBoxStockIndex'))
    s_stock_index.select_by_value(stock_index)
    # if stock_index != 'S&P 500':
    #     while driver.find_element_by_id('companyList') == comp_pre_stock_index:
    #         time.sleep(3)

    comp_pre_year = driver.find_element_by_id('companyList')
    for year_of_filing in years_of_filing:
        print('-' * 10)
        print(f'select year of filing: {year_of_filing}')
        s_year = Select(driver.find_element_by_id('searchBoxYear'))
        s_year.select_by_value(year_of_filing)
        time.sleep(10)
        # if year_of_filing != "2009":
        #     while comp_pre_year == driver.find_element_by_id('companyList'):
        #         print('stuck year')
        #         time.sleep(2)

        folder_path = f'./results/{year_of_filing}/{stock_index}'
        if not os.path.exists(folder_path):
            os.makedirs(folder_path)

        link_pageination = driver.find_elements_by_id('pagination')
        link_pages = link_pageination[0].find_elements_by_class_name("page")
        num_pages = len(link_pages)

        num_records = extract_num_records(driver.find_element_by_id('lblFoundCount').text)

        if os.path.exists(f'./results/{stock_index}_{year_of_filing}.csv'):
            df_reports_extracts = pd.read_csv(f'./results/{stock_index}_{year_of_filing}.csv', index_col=0)
            if df_reports_extracts.shape[0] == num_records:
                continue
            elif df_reports_extracts.shape[0] > num_records:
                raise Exception
            else:
                reports_extracts = df_reports_extracts.to_dict(orient='records')
                start_page = df_reports_extracts['page'].max()
                start_idx_row = df_reports_extracts.loc[df_reports_extracts['page'] == start_page, 'idx_row'].max() + 1
                if start_idx_row >= 100:
                    start_page += 1
                    start_idx_row = 0
        else:
            reports_extracts = []
            start_page = 0
            start_idx_row = 0

        WebDriverWait(driver, 30).until(EC.visibility_of_any_elements_located((By.ID, 'pagination')))
        link_pageination = driver.find_elements_by_id('pagination')
        link_pages = driver.find_elements_by_id('pagination')[0].find_elements_by_class_name("page")
        num_pages = len(link_pages)
        print(f'number of pages: {num_pages}')

        comp_pre_page = driver.find_element_by_id('companyList')
        for idx_page in range(start_page, num_pages):
            print('-' * 5)
            print(f'idx_page {idx_page}')
            # while not (link_pages[idx_page].is_displayed() and link_pages[idx_page].is_enabled()):
            #     time.sleep(1)
            if driver.find_element_by_css_selector("#pagination > span.page.current").text != str(idx_page + 1):
                link_pages = driver.find_elements_by_id('pagination')[1].find_elements_by_class_name("page")
                driver.execute_script("arguments[0].click();", link_pages[idx_page])
                # link_pages[idx_page].click()

            # if idx_page != 0:
            #     while driver.find_element_by_id('companyList') == comp_pre_page:
            #         time.sleep(2)
            time.sleep(3)
            link_table = driver.find_element_by_id('companyList')
            rows = link_table.find_elements_by_tag_name("tr")
            print(f"number of rows: {len(rows)}")
            if idx_page != start_page:
                start_idx_row = 0

            retry_name_not_match = 0
            idx_row = start_idx_row
            while idx_row < len(rows):
                print('--')
                print(f"idx_row: {idx_row}")
                row = rows[idx_row]
                tds = row.find_elements_by_tag_name('td')[1:]
                tds_text = [td.text for td in tds]

                cols = ['Company Name', 'Ticker', 'Industry Group', 'Financial Year End', 'Issue', 'Stock Index',
                        'Report']
                dict_info_row = dict(zip(cols, tds_text))
                dict_info_row['idx_row'] = idx_row
                dict_info_row['stock_index'] = stock_index
                dict_info_row['year_of_filing'] = year_of_filing
                dict_info_row['page'] = idx_page
                print(dict_info_row["Company Name"])
                if "View" in dict_info_row['Report']:
                    print('report available, starting parsing')
                    link = tds[-1].find_element_by_tag_name('a')
                    # WebDriverWait(driver, 10).until(EC.element_to_be_clickable((By.ID, link.id))).click()
                    # link_report = driver.find_element_by_id('secAbstractDetailsOverlay')
                    # time.sleep(5)

                    # try:
                    #     driver.find_element_by_id('boxclose').click()
                    # except:
                    #     pass

                    # while True:
                    #     print('click attempt')
                    #     try:
                    #         link.click()
                    #         break
                    #     except:
                    #         time.sleep(1)
                    # time.sleep(3)

                    isLinkBroken = False
                    dict_info_row['linkBroken'] = "False"
                    attempts = 1
                    while True:
                        print(f'{attempts} attempts')
                        try:
                            driver.execute_script("arguments[0].click();", link)
                            time.sleep(1)
                            WebDriverWait(driver, 20).until(EC.invisibility_of_element((By.ID, 'busyIndicator')))
                            time.sleep(1)
                            WebDriverWait(driver, 20).until(EC.visibility_of_element_located((By.ID, 'boxAD')))
                            link_report = driver.find_element_by_id('boxAD')
                            break
                        except:
                            attempts += 1
                            if attempts >= 5:
                                isLinkBroken = True
                                dict_info_row['linkBroken'] = "True"
                                print('link is broken')
                                break

                    if not isLinkBroken:
                        comp_name_ = dict_info_row['Company Name'].replace(' ', "_").replace("/", '')

                        # save html report
                        WebDriverWait(driver, 20).until(EC.visibility_of_element_located((By.CLASS_NAME, 'printing')))
                        driver.execute_script("var element = arguments[0];element.parentNode.removeChild(element);",
                                              driver.find_element_by_class_name('printing'))
                        link_html = driver.find_element_by_xpath('/html')
                        html_text = link_html.get_attribute('outerHTML')
                        # print(html_text)
                        with open(f'{folder_path}/{comp_name_}_{year_of_filing}.html', 'w', encoding='utf-8') as f:
                            f.write(html_text)
                        dict_info_row['LinkedFile'] = f'=HYPERLINK("{folder_path}/{comp_name_}_{year_of_filing}.html", "{comp_name_}_{year_of_filing}")'

                        link_report = driver.find_element_by_id('boxAD')
                        # print(link_report.get_attribute('innerHTML'))
                        html_report = link_report.get_attribute('innerHTML')

                        # get attributes
                        dict_info_row.update(get_info_from_report(html_report))

                        if dict_info_row['r_Company_Name'].replace(' ', '') != dict_info_row['Company Name'].replace(
                                ' ', ''):
                            retry_name_not_match += 1
                            WebDriverWait(driver, 20).until(EC.element_to_be_clickable((By.ID, 'boxclose')))
                            while True:
                                driver.execute_script("arguments[0].click();", driver.find_element_by_id('boxclose'))
                                time.sleep(2)
                                if EC.invisibility_of_element((By.ID, 'boxclose')):
                                    break
                            if retry_name_not_match >= 5:
                                idx_row += 1
                                continue
                            else:
                                continue

                        # get excerpts
                        excerpts = get_excerpts(html_report)
                        dict_info_row.update(dict(Counter(excerpts)))

                        WebDriverWait(driver, 20).until(EC.element_to_be_clickable((By.ID, 'boxclose')))
                        while True:
                            driver.execute_script("arguments[0].click();", driver.find_element_by_id('boxclose'))
                            time.sleep(2)
                            if EC.invisibility_of_element((By.ID, 'boxclose')):
                                break

                        print('done')
                        time.sleep(random.randint(3, 5))

                reports_extracts.append(dict_info_row)
                df_reports = pd.DataFrame(reports_extracts, index=list(range(len(reports_extracts))))
                # print(f'extract numer of vewreports: {df_reports.shape[0]}')
                df_reports.to_excel(f'./results/{stock_index}_{year_of_filing}.xlsx')
                df_reports.to_csv(f'./results/{stock_index}_{year_of_filing}.csv')
                idx_row += 1

# # %%
#
# link_table = driver.find_element_by_id('companyList')
# rows = link_table.find_elements_by_tag_name("tr")
# print(f"number of rows: {len(rows)}")
# for idx_row in range(0, 1):
#     print('--')
#     print(f"idx_row: {idx_row}")
#     row = rows[idx_row]
#     tds = row.find_elements_by_tag_name('td')[1:]
#     print(tds[-1])
#     tds[-1].find_element_by_tag_name('a').click()
#
# # %%
# link_pages = driver.find_elements_by_id('pagination')[1].find_elements_by_class_name("page")
# link_pages[3].click()
# # %%
# idx_page = 3
# if driver.find_element_by_css_selector("#pagination > span.page.current").text != str(idx_page + 1):
#     driver.find_elements_by_id('pagination')[1].find_elements_by_class_name("page")[idx_page].click()
#
# # %%
# driver.find_element_by_id('boxclose').is_displayed()
#
# # %%
# driver.find_element_by_id('boxAD').is_displayed()
# # %%
# driver.execute_script("arguments[0].click();", driver.find_element_by_id('canvas'))
# # %%
# link_report = driver.find_element_by_id('boxAD')
# # print(link_report.get_attribute('innerHTML'))
# html_report = link_report.get_attribute('innerHTML')
# # print(html_report)
#
# soup_report = BeautifulSoup(html_report)
# # %%
# tblexcerpts = soup_report.find(id='tblexcerpts')
# # %%
# excerpts = []
# for tr in tblexcerpts.contents[1].contents[2:]:
#     excerpts.append(tr.contents[2].contents[0])
# print(excerpts)
#
# # %%
# link_table = driver.find_element_by_id('companyList')
# rows = link_table.find_elements_by_tag_name("tr")
#
# # %%
#
# row = rows[47]
# tds = row.find_elements_by_tag_name('td')[1:]
# tds_text = [td.text for td in tds]
#
# cols = ['Company Name', 'Ticker', 'Industry Group', 'Financial Year End', 'Issue', 'Stock Index', 'Report']
# dict_info_row = dict(zip(cols, tds_text))
# dict_info_row['idx_row'] = idx_row
# dict_info_row['stock_index'] = stock_index
# dict_info_row['year_of_filing'] = year_of_filing
# dict_info_row['page'] = idx_page
#
# # %%
# dict_info_row['Company Name']
#
# # %%
# link_report = driver.find_element_by_id('boxAD')
# # print(link_report.get_attribute('innerHTML'))
# html_report = link_report.get_attribute('innerHTML')
#
# # get attributes
# dict_info_row.update(get_info_from_report(html_report))
#
# # %%
# print(dict_info_row['r_Company_Name'].replace(' ', '') == dict_info_row['Company Name'].replace(' ', ''))
