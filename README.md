# 光学展台远程实习

课堂、主讲操作台、可移动参考探头和两套观察端使用共同的物理展台。

合成设备数据位于 `fixtures/`，字段及运行时约定见 `protocol.md`。Python 3.11 运行环境可从 `vendor/` 使用 `python -m pip install --require-hashes -r requirements.txt` 安装锁定依赖。运行 `python -m unittest discover -s tests -v` 校验输入介质和协议样本。
