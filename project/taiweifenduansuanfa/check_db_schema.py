import pymysql
from config import get_database_config

def check_database_schema():
    """检查数据库表结构"""
    config = get_database_config()
    
    try:
        connection = pymysql.connect(**config)
        cursor = connection.cursor()
        
        # 检查mold_positions表结构
        cursor.execute("DESCRIBE mold_positions")
        columns = cursor.fetchall()
        
        print("mold_positions表结构:")
        print("字段名\t\t数据类型\t\t是否为空\t\t默认值\t\t说明")
        print("-" * 80)
        for column in columns:
            print(f"{column[0]}\t\t{column[1]}\t\t{column[2]}\t\t{column[3]}\t\t{column[4]}")
        
        # 检查segments表结构
        cursor.execute("DESCRIBE segments")
        columns = cursor.fetchall()
        
        print("\nsegments表结构:")
        print("字段名\t\t数据类型\t\t是否为空\t\t默认值\t\t说明")
        print("-" * 80)
        for column in columns:
            print(f"{column[0]}\t\t{column[1]}\t\t{column[2]}\t\t{column[3]}\t\t{column[4]}")
        
        cursor.close()
        connection.close()
        
    except Exception as e:
        print(f"检查数据库结构失败: {e}")

if __name__ == "__main__":
    check_database_schema() 