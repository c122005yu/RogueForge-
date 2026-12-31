#作用让 python -m rogueforge 能启动程序。
"""这样有两种启动方式：

rogueforge ... → 走 pyproject.toml 注册的脚本入口

python -m rogueforge ... → 走 __main__.py

两者最终都进 cli.py 的 app."""