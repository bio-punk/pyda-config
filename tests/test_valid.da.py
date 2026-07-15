{
    # 顶层裸 dict,带注释
    "name": "a-cluster",
    "host": "login01.example.edu",
    "port": 22,
    "sudo": False,                          # bool 是 Constant,不是 Name
    "tags": ["cpu", "gpu"],                 # 列表
    "quota": -1,                            # 一元负号 OK
    "ratio": +0.5,                          # 一元正号 OK
    "nested": {
        "storage": {
            "shared": "/shared/a",
            "quota_gb": 5000,
            "purge_days": 30,
        },
        "partitions": [
            {"name": "cpu", "max_walltime": "72:00:00"},
            {"name": "gpu", "gres": "gpu:a100:4", "max_walltime": "48:00:00"},
        ],
    },
    "notes": None,                          # None 是 Constant
    "empty": {},                            # 空 dict OK
}
