# 开发工程师测试题-2026

本仓库为线上测试题提交内容，包含两道 Python 编程题的实现、说明文档、测试用例和输出 CSV。

## 题目一

从中国货币网英文 Bond Information 页面获取公开数据：

- 页面地址：https://www.chinamoney.com.cn/english/bdInfo/
- 条件：Bond Type = Treasury Bond，Issue Year = 2023
- 输出列：ISIN, Bond Code, Issuer, Bond Type, Issue Date, Latest Rating
- 输出文件：`treasury_bond_2023.csv`

实现文件：`python_test/bond_fetcher.py`

运行命令：

```bash
python -m python_test.bond_fetcher
```

也可以使用入口文件：

```bash
python main.py
```

## 题目二

实现自定义正则匹配函数 `reg_search(text, regex_list)`。

实现文件：`python_test/reg_search.py`

运行示例：

```bash
python -m python_test.reg_search
```

预期输出：

```python
[{'标的证券': '600900.SH', '换股期限': ['2023-06-02', '2027-06-01']}]
```

## 测试

本项目只使用 Python 标准库，无第三方依赖。

```bash
python -m unittest discover -s tests -v
```

## 实现说明

题目一没有直接解析 HTML 页面，而是通过浏览器开发者工具 Network 找到页面实际调用的 JSON 接口：

```text
https://www.chinamoney.com.cn/ags/ms/cm-u-bond-md/BondMarketInfoListEN
```

接口参数中：

- `bondType=100001` 表示 Treasury Bond
- `issueYear=2023` 表示发行年份 2023
- `pageSize=15` 控制每页条数
- `pageNo` 控制页码

程序循环请求分页数据，读取 `data.resultList`，再把接口字段映射成题目要求的 CSV 字段。

题目二把普通正则和自定义字段抽取分开处理：

- 普通正则：使用 `re.findall`
- `标的证券`：提取 `股票代码：600900.SH` 中的股票代码
- `换股期限`：提取中文日期并格式化为 `yyyy-mm-dd`

