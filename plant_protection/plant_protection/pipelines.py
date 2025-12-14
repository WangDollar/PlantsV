# import csv
# import logging
# from itemadapter import ItemAdapter
# from scrapy.exceptions import DropItem
# from pymongo import MongoClient  # 新增导入
#
#
# class MongoDBPipeline:
#     def __init__(self, mongo_uri, mongo_db):
#         self.mongo_uri = mongo_uri
#         self.mongo_db = mongo_db
#         self.client = None
#         self.db = None
#         self.collection = None
#         self.logger = logging.getLogger(__name__)
#
#     @classmethod
#     def from_crawler(cls, crawler):
#         return cls(
#             mongo_uri=crawler.settings.get('MONGO_URI', 'mongodb://localhost:27017'),
#             mongo_db=crawler.settings.get('MONGO_DATABASE', 'plant_protection')
#         )
#
#     def open_spider(self, spider):
#         self.client = MongoClient(self.mongo_uri)
#         self.db = self.client[self.mongo_db]
#         self.collection = self.db['plants']
#         self.logger.info("Connected to MongoDB")
#
#     def close_spider(self, spider):
#         if self.client:
#             self.client.close()
#             self.logger.info("Closed MongoDB connection")
#
#     def process_item(self, item, spider):
#         try:
#             # 使用与CSV管道相同的数据清洗和验证逻辑
#             cleaned_item = self.clean_item(item)
#             if not self.validate_item(cleaned_item):
#                 raise DropItem(f"无效数据被丢弃: {dict(cleaned_item)}")
#
#             item_id = self.get_item_id(cleaned_item)
#             if self.collection.find_one({"_id": item_id}):
#                 raise DropItem(f"重复数据被丢弃: {dict(cleaned_item)}")
#
#             # 插入MongoDB
#             data = dict(cleaned_item)
#             data['_id'] = item_id  # 使用相同ID作为主键
#             self.collection.insert_one(data)
#
#             return item
#         except Exception as e:
#             self.logger.error(f"MongoDB处理失败: {e}")
#             raise DropItem(f"MongoDB处理失败: {e}")
#
#     # 复用CSV管道中的工具方法
#     clean_item = PlantProtectionPipeline.clean_item
#     validate_item = PlantProtectionPipeline.validate_item
#     get_item_id = PlantProtectionPipeline.get_item_id
#
#
# class PlantProtectionPipeline:
#     def __init__(self):
#         self.logger = logging.getLogger(__name__)
#         self.seen_items = set()  # 用于去重
#         # 如果要启用CSV存储，取消下面这行的注释
#         # self.csv_enabled = True
#
#     def open_spider(self, spider):
#         """爬虫启动时初始化CSV文件"""
#         # 如果要启用CSV存储，取消下面这个if块的注释
#         # if getattr(self, 'csv_enabled', False):
#         #     self.file = open("plant_data.csv", "w", encoding="utf-8-sig", newline="")
#         #     self.writer = csv.writer(self.file)
#         #     self.header = [
#         #         "中文名", "拉丁名", "科名", "保护级别", "详情页链接",
#         #         "形态特征", "生长环境", "海拔", "分布", "来源页码"
#         #     ]
#         #     self.writer.writerow(self.header)
#         #     self.logger.info("CSV文件已初始化")
#
#     def process_item(self, item, spider):
#         """处理每个item"""
#         try:
#             # 1. 数据清洗
#             cleaned_item = self.clean_item(item)
#
#             # 2. 数据验证
#             if not self.validate_item(cleaned_item):
#                 raise DropItem(f"无效数据被丢弃: {dict(cleaned_item)}")
#
#             # 3. 数据去重
#             item_id = self.get_item_id(cleaned_item)
#             if item_id in self.seen_items:
#                 raise DropItem(f"重复数据被丢弃: {dict(cleaned_item)}")
#             self.seen_items.add(item_id)
#
#             # 4. 写入CSV
#             # 如果要启用CSV存储，取消下面这行的注释
#             # self.write_to_csv(cleaned_item)
#
#             return item
#
#         except Exception as e:
#             self.logger.error(f"处理item失败: {e}", exc_info=True)
#             raise DropItem(f"处理失败: {e}")
#
#     # ... (保留原有的clean_item, validate_item, get_item_id方法)
#
#     def write_to_csv(self, item):
#         """将数据写入CSV文件"""
#         adapter = ItemAdapter(item)
#         try:
#             self.writer.writerow([
#                 adapter.get("chinese_name", ""),
#                 adapter.get("latin_name", ""),
#                 adapter.get("family", ""),
#                 adapter.get("protection_level", ""),
#                 adapter.get("detail_url", ""),
#                 adapter.get("morphology", ""),
#                 adapter.get("habitat", ""),
#                 adapter.get("altitude", ""),
#                 adapter.get("distribution", ""),
#                 adapter.get("page", "")
#             ])
#         except Exception as e:
#             self.logger.error(f"写入CSV失败: {e}")
#             raise
#
#     def close_spider(self, spider):
#         """爬虫关闭时清理资源"""
#         # 如果要启用CSV存储，取消下面这个if块的注释
#         # if getattr(self, 'csv_enabled', False):
#         #     self.file.close()
#         #     self.logger.info(f"CSV文件已保存，共处理 {len(self.seen_items)} 条唯一数据")



# 在pipelines.py中添加以下类

import pymysql
from itemadapter import ItemAdapter
from scrapy.exceptions import DropItem
import logging

class PlantProtectionPipeline:
    """数据清洗和验证的基类"""
    def clean_item(self, item):
        """数据清洗"""
        adapter = ItemAdapter(item)
        for field in adapter.field_names():
            if isinstance(adapter.get(field), str):
                adapter[field] = adapter.get(field).strip()
        return adapter.item

    def validate_item(self, item):
        """数据验证"""
        adapter = ItemAdapter(item)
        # 必须有中文名和拉丁名
        if not adapter.get('chinese_name') or not adapter.get('latin_name'):
            return False
        return True

    def get_item_id(self, item):
        """生成唯一ID用于去重"""
        return f"{item.get('chinese_name')}-{item.get('latin_name')}"

class MySQLPipeline:
    def __init__(self, host, database, user, password, port):
        self.host = host
        self.database = database
        self.user = user
        self.password = password
        self.port = port
        self.logger = logging.getLogger(__name__)
        self.conn = None
        self.cursor = None
        self.plant_pipeline = PlantProtectionPipeline()  # 创建实例

    @classmethod
    def from_crawler(cls, crawler):
        return cls(
            host=crawler.settings.get('MYSQL_HOST', 'localhost'),
            database=crawler.settings.get('MYSQL_DATABASE', 'plant_protection_db'),
            user=crawler.settings.get('MYSQL_USER', 'root'),
            password=crawler.settings.get('MYSQL_PASSWORD', ''),
            port=crawler.settings.get('MYSQL_PORT', 3306)
        )

    def open_spider(self, spider):
        try:
            self.conn = pymysql.connect(
                host=self.host,
                user=self.user,
                password=self.password,
                database=self.database,
                port=self.port,
                charset='utf8mb4',
                cursorclass=pymysql.cursors.DictCursor
            )
            self.cursor = self.conn.cursor()
            self.logger.info("Connected to MySQL database")
        except Exception as e:
            self.logger.error(f"Failed to connect to MySQL: {e}")
            raise

    def close_spider(self, spider):
        if self.conn:
            self.conn.close()
            self.logger.info("Closed MySQL connection")

    def process_item(self, item, spider):
        try:
            # 使用PlantProtectionPipeline的方法清洗和验证数据
            cleaned_item = self.plant_pipeline.clean_item(item)
            if not self.plant_pipeline.validate_item(cleaned_item):
                raise DropItem(f"Invalid item dropped: {dict(cleaned_item)}")

            # 检查是否已存在
            self.cursor.execute(
                "SELECT id FROM protected_plants WHERE chinese_name = %s AND latin_name = %s",
                (cleaned_item.get('chinese_name'), cleaned_item.get('latin_name'))
            )
            if self.cursor.fetchone():
                raise DropItem(f"Duplicate item dropped: {dict(cleaned_item)}")

            # 插入数据
            sql = """
            INSERT INTO protected_plants (
                chinese_name, latin_name, family, protection_level, 
                detail_url, morphology, habitat, altitude, distribution, source_page
            ) VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s)
            """
            self.cursor.execute(sql, (
                cleaned_item.get('chinese_name'),
                cleaned_item.get('latin_name'),
                cleaned_item.get('family'),
                cleaned_item.get('protection_level'),
                cleaned_item.get('detail_url'),
                cleaned_item.get('morphology'),
                cleaned_item.get('habitat'),
                cleaned_item.get('altitude'),
                cleaned_item.get('distribution'),
                cleaned_item.get('page')
            ))
            self.conn.commit()
            self.logger.debug(f"Item stored in MySQL: {dict(cleaned_item)}")
            return item
        except Exception as e:
            self.conn.rollback()
            self.logger.error(f"Error storing item in MySQL: {e}")
            raise DropItem(f"MySQL processing failed: {e}")