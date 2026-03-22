"""Add pregnancy milestones table and update pregnancies

Revision ID: 002_pregnancy_milestones
Revises: 001_initial
Create Date: 2024-01-15 00:00:00.000000

"""
from alembic import op
import sqlalchemy as sa
from sqlalchemy.dialects import postgresql
from datetime import date

# revision identifiers, used by Alembic.
revision = '002_pregnancy_milestones'
down_revision = '001_initial'
branch_labels = None
depends_on = None


def upgrade() -> None:
    # Add last_period_date column to pregnancies table
    op.add_column('pregnancies', sa.Column('last_period_date', sa.Date(), nullable=True))
    
    # Update existing records (set last_period_date = due_date - 280 days)
    op.execute("""
        UPDATE pregnancies 
        SET last_period_date = due_date - INTERVAL '280 days'
        WHERE last_period_date IS NULL
    """)
    
    # Make last_period_date NOT NULL after populating
    op.alter_column('pregnancies', 'last_period_date', nullable=False)
    
    # Add updated_at column
    op.add_column('pregnancies', sa.Column('updated_at', sa.DateTime(timezone=True), nullable=True))
    
    # Drop start_date column (replaced by last_period_date)
    op.drop_column('pregnancies', 'start_date')
    
    # Create pregnancy_milestones table
    op.create_table('pregnancy_milestones',
        sa.Column('id', postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column('week', sa.Integer(), nullable=False),
        sa.Column('title', sa.String(length=200), nullable=False),
        sa.Column('description', sa.Text(), nullable=False),
        sa.Column('baby_size_comparison', sa.String(length=100), nullable=True),
        sa.Column('baby_length_cm', sa.Integer(), nullable=True),
        sa.Column('baby_weight_grams', sa.Integer(), nullable=True),
        sa.Column('development_highlights', sa.Text(), nullable=True),
        sa.Column('mom_changes', sa.Text(), nullable=True),
        sa.Column('checkup_reminders', sa.Text(), nullable=True),
        sa.Column('created_at', sa.Date(), server_default=sa.text('CURRENT_DATE'), nullable=True),
        sa.Column('updated_at', sa.Date(), server_default=sa.text('CURRENT_DATE'), nullable=True),
        sa.PrimaryKeyConstraint('id')
    )
    op.create_index(op.f('ix_pregnancy_milestones_week'), 'pregnancy_milestones', ['week'], unique=True)
    
    # Insert milestone data for weeks 1-40
    insert_milestones()


def downgrade() -> None:
    op.drop_index(op.f('ix_pregnancy_milestones_week'), table_name='pregnancy_milestones')
    op.drop_table('pregnancy_milestones')
    
    # Add back start_date column
    op.add_column('pregnancies', sa.Column('start_date', sa.Date(), nullable=True))
    
    # Migrate data back
    op.execute("""
        UPDATE pregnancies 
        SET start_date = last_period_date
    """)
    
    op.drop_column('pregnancies', 'updated_at')
    op.drop_column('pregnancies', 'last_period_date')


def insert_milestones():
    """Insert pre-defined milestone data for all 40 weeks"""
    milestones = [
        # Week 1-4: Early preparation
        (1, "月经期", "这是孕期的第一周，实际上你还在月经期。医生通常从末次月经的第一天开始计算孕期。", "月经", None, None, "身体正在为可能的怀孕做准备", "月经期间注意休息，保持良好卫生习惯", "开始补充叶酸（400-800 微克/天）"),
        (2, "排卵期", "排卵期通常在月经周期的第 14 天左右。这是受孕的最佳时机。", " - ", None, None, "卵子从卵巢释放，准备受精", "注意身体的排卵信号，如体温升高、分泌物变化", "继续补充叶酸，保持健康生活方式"),
        (3, "受精着床", "受精卵正在向子宫移动并准备着床。", " - ", 0.1, None, "受精卵开始分裂，形成囊胚", "可能会有轻微的着床出血或腹部不适", "避免剧烈运动，保持心情放松"),
        (4, "怀孕确认", "可以通过验孕棒检测是否怀孕。HCG 激素开始分泌。", "罂粟种子", 0.1, 0.5, "胚胎开始形成三层结构", "可能会感到疲劳、乳房胀痛", "确认怀孕后预约第一次产检"),
        
        # Week 5-8: Organ formation
        (5, "心脏开始跳动", "宝宝的心脏开始形成并跳动。", "苹果籽", 0.2, 1, "心脏开始跳动，神经管形成", "早孕反应可能开始，如恶心、呕吐", "第一次产检，确认宫内妊娠"),
        (6, "器官发育", "主要器官开始发育，包括大脑、肺、肝脏。", "小扁豆", 0.3, 2, "面部特征开始形成，出现眼睛、耳朵的雏形", "疲劳感加重，尿频明显", "继续补充叶酸，避免接触有害物质"),
        (7, "快速生长", "胚胎快速生长，长度翻倍。", "蓝莓", 0.5, 3, "手臂和腿的芽开始出现", "可能出现孕吐高峰，食欲改变", "少量多餐，缓解孕吐"),
        (8, "胚胎期结束", "胚胎期结束，进入胎儿期。所有主要器官已形成。", "覆盆子", 0.6, 4, "手指和脚趾开始分离，尾巴消失", "乳房增大，乳晕颜色加深", "第一次 B 超检查看到胎心"),
        
        # Week 9-12: End of first trimester
        (9, "胎儿期开始", "正式进入胎儿期，生长速度惊人。", "葡萄", 0.9, 5, "器官继续发育，开始有微小动作", "孕吐可能持续，情绪波动", "建立孕期档案，定期产检"),
        (10, "指甲形成", "手指甲和脚趾甲开始生长。", "金桔", 1.2, 6, "眼睑形成并闭合，外生殖器开始发育", "腹部可能开始微微隆起", "穿着宽松舒适的衣物"),
        (11, "反射动作", "胎儿开始有反射动作，如握拳。", "无花果", 1.6, 8, "声带形成，肾脏开始产生尿液", "皮肤可能出现妊娠纹", "使用防妊娠纹霜，保持皮肤滋润"),
        (12, "孕早期结束", "孕早期结束，流产风险显著降低。", "李子", 2.1, 14, "所有器官已形成，开始协调工作", "孕吐症状可能开始缓解", "NT 检查（11-13 周+6 天）"),
        
        # Week 13-16: Second trimester begins
        (13, "孕中期开始", "进入相对舒适的孕中期。", "豌豆荚", 2.5, 20, "指纹形成，开始有吞咽动作", "精力恢复，食欲好转", "开始胎教，与宝宝交流"),
        (14, "性别可辨", "外生殖器发育，B 超可能看出性别。", "柠檬", 2.9, 28, "面部肌肉发育，会做表情", "腹部明显隆起，体重增加", "唐氏筛查（15-20 周）"),
        (15, "听力发展", "耳朵移动到最终位置，开始能听到声音。", "洋葱", 3.3, 35, "骨骼开始硬化，特别是长骨", "可能感到腹部有轻微胎动", "避免噪音，多听舒缓音乐"),
        (16, "胎动初现", "有些妈妈开始感觉到胎动。", "牛油果", 3.7, 45, "腿部发育超过手臂，比例更协调", "食欲增加，注意控制体重", "大排畸检查预约（20-24 周）"),
        
        # Week 17-20: Active growth
        (17, "听觉灵敏", "能听到妈妈的心跳和外界声音。", "梨", 4.1, 55, "皮下脂肪开始沉积", "胎动更明显，像蝴蝶扇动", "与宝宝说话，进行语言胎教"),
        (18, "睡眠周期", "开始形成睡眠和清醒的周期。", "甜椒", 4.5, 65, "视网膜开始感光，对光有反应", "可能出现腰背疼痛", "左侧卧睡，使用孕妇枕"),
        (19, "保护涂层", "皮肤表面形成胎脂，保护皮肤。", "番茄", 4.9, 80, "味蕾形成，能尝到羊水的味道", "腹部瘙痒，注意保湿", "大排畸 B 超检查",),
        (20, "孕期过半", "恭喜！孕期已经过半。", "香蕉", 5.3, 100, "吞咽羊水，练习呼吸动作", "可能感到呼吸短促", "糖耐量检查预约（24-28 周）"),
        
        # Week 21-24: Viability
        (21, "活动频繁", "胎动更加频繁有力。", "胡萝卜", 5.7, 115, "骨髓开始制造血细胞", "腹部沉重，行动不便", "数胎动，每天固定时间"),
        (22, "眉毛睫毛", "眉毛和睫毛开始生长。", "西葫芦", 6.1, 130, "肺部继续发育，产生表面活性物质", "可能出现水肿", "减少盐分摄入，抬高双腿"),
        (23, "肺部发育", "肺部血管发育，为呼吸做准备。", "芒果", 6.5, 150, "大脑快速发育，神经元连接增加", "可能出现假性宫缩", "学习拉玛泽呼吸法"),
        (24, "可存活", "如果早产，在精心护理下可能存活。", "玉米", 6.9, 170, "眼睛完全形成，能眨眼", "糖耐量检查筛查妊娠糖尿病", "糖耐量检查（OGTT）"),
        
        # Week 25-28: Third trimester approaches
        (25, "体重增长", "胎儿体重快速增长。", "椰子", 7.3, 190, "肺部发育表面活性物质", "体重快速增加，注意控制", "控制饮食，适量运动"),
        (26, "眼睛睁开", "眼睛可以睁开，能分辨光线。", "葱", 7.7, 210, "大脑对光和声音有反应", "可能出现妊娠纹", "继续涂抹防妊娠纹产品"),
        (27, "孕晚期前奏", "孕中期即将结束。", "花椰菜", 8.1, 230, "肺部发育接近成熟", "可能出现胃灼热、便秘", "少食多餐，避免辛辣食物"),
        (28, "孕晚期开始", "进入孕晚期，需要更频繁产检。", "茄子", 8.5, 250, "神经系统发育完善，能调节体温", "产检频率增加到每 2 周一次", "开始准备待产包"),
        
        # Week 29-32: Final growth phase
        (29, "打嗝", "胎儿会打嗝，这是正常现象。", "南瓜", 8.9, 280, "肺部继续成熟，练习呼吸", "可能出现呼吸急促", "练习深呼吸，保持良好姿势"),
        (30, "大脑发育", "大脑快速发育，沟回增多。", "卷心菜", 9.3, 310, "免疫系统发育，从母体获得抗体", "可能出现失眠", "左侧卧睡，睡前喝温牛奶"),
        (31, "脂肪积累", "皮下脂肪积累，身体更圆润。", "椰子", 9.7, 340, "骨骼变硬，但头骨仍柔软", "腹部沉重，行动缓慢", "避免长时间站立或行走"),
        (32, "胎位固定", "大多数胎儿此时头位向下。", "韭菜", 10.1, 380, "指甲长到指尖，头发浓密", "可能出现耻骨疼痛", "骨盆检查，确认胎位"),
        
        # Week 33-36: Preparing for birth
        (33, "骨骼硬化", "骨骼继续硬化，除了头骨。", "菠萝", 10.5, 420, "肺部接近成熟，能自主呼吸", "可能出现水肿加重", "抬高双腿，穿弹力袜"),
        (34, "免疫系统", "免疫系统继续发育，获得母体抗体。", "哈密瓜", 10.9, 460, "胎脂开始脱落，皮肤变光滑", "可能出现漏尿", "做凯格尔运动，加强盆底肌"),
        (35, "肺部成熟", "肺部基本成熟，出生后能自主呼吸。", "冬瓜", 11.3, 500, "身体各器官发育完善", "可能出现宫缩频繁", "每周产检，监测胎心"),
        (36, "足月准备", "接近足月，随时可能分娩。", "木瓜", 11.7, 550, "头可能已经入盆", "可能出现见红或破水", "准备好待产包和证件"),
        
        # Week 37-40: Full term
        (37, "足月", "恭喜！宝宝已经足月，随时可以出生。", "西瓜", 12.1, 600, "器官完全成熟，准备出生", "等待分娩信号", "注意临产征兆：见红、破水、规律宫缩"),
        (38, "等待发动", "继续等待自然发动。", "香瓜", 12.5, 650, "胎脂减少，皮肤粉嫩", "可能出现腹泻、腰酸", "保持电话畅通，随时准备去医院"),
        (39, "成熟宝宝", "宝宝完全成熟，准备见面。", "小西瓜", 12.9, 700, "肺部完全成熟，免疫系统完善", "焦虑和期待交织", "放松心情，适当散步促进分娩"),
        (40, "预产期", "预产期到了！宝宝随时可能降临。", "大西瓜", 13.3, 750, "一切准备就绪，等待发动", "密切关注临产信号", "如超过预产期 1 周未发动，咨询医生"),
    ]
    
    for week, title, desc, size, length, weight, dev, mom, checkup in milestones:
        op.execute("""
            INSERT INTO pregnancy_milestones 
            (id, week, title, description, baby_size_comparison, baby_length_cm, 
             baby_weight_grams, development_highlights, mom_changes, checkup_reminders)
            VALUES (gen_random_uuid(), %s, %s, %s, %s, %s, %s, %s, %s, %s)
        """, (week, title, desc, size, length, weight, dev, mom, checkup))
