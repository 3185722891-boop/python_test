import unittest

from python_test.reg_search import reg_search


class RegSearchTests(unittest.TestCase):
    def test_sample_from_question(self):
        text = """
        标的证券：本期发行的证券为可交换为发行人所持中国长江电力股份
        有限公司股票（股票代码：600900.SH，股票简称：长江电力）的可交换公司债
        券。
        换股期限：本期可交换公司债券换股期限自可交换公司债券发行结束
        之日满 12 个月后的第一个交易日起至可交换债券到期日止，即 2023 年 6 月 2
        日至 2027 年 6 月 1 日止。
        """

        rules = [{
            "标的证券": "*自定义*",
            "换股期限": "*自定义*",
        }]

        self.assertEqual(
            reg_search(text, rules),
            [{
                "标的证券": "600900.SH",
                "换股期限": ["2023-06-02", "2027-06-01"],
            }],
        )

    def test_plain_regex_rule(self):
        text = "联系人：张三，邮箱：demo@example.com；备用邮箱：test@company.cn"
        rules = [{"邮箱": r"[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}"}]

        self.assertEqual(
            reg_search(text, rules),
            [{"邮箱": ["demo@example.com", "test@company.cn"]}],
        )


if __name__ == "__main__":
    unittest.main()
