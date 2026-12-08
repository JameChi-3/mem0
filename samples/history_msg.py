# 生成一些示例，用于测试 agent memory。
# 每个元素代表一个 session；run_id 是会话隔离边界。
# 每组都可以直接传给 Memory.add(messages, user_id=..., run_id=...)。

HISTORY_GROUPS = [
    {
        "user_id": "alice",
        "run_id": "alice-session-01",
        "messages": [
            {"role": "user", "content": "我叫 Alice，住在上海。"},
            {"role": "assistant", "content": "你好 Alice，我记住了你住在上海。"},
            {"role": "user", "content": "我喜欢喝不加糖的拿铁，周末通常会去图书馆。"},
            {"role": "assistant", "content": "好的，你喜欢不加糖的拿铁，周末常去图书馆。"},
        ],
    },
    {
        "user_id": "alice",
        "run_id": "alice-session-02",
        "messages": [
            {"role": "user", "content": "我最近在做一个移动端应用改版项目。"},
            {"role": "assistant", "content": "明白，你正在参与移动端应用改版项目。"},
            {"role": "user", "content": "相比电子书，我更喜欢读纸质书，尤其喜欢科幻小说。"},
            {"role": "assistant", "content": "好的，你偏好纸质书，尤其喜欢科幻小说。"},
        ],
    },
    {
        "user_id": "alice",
        "run_id": "alice-session-03",
        "messages": [
            {"role": "user", "content": "下周我会去杭州出差一周。"},
            {"role": "assistant", "content": "我记住了，你下周会去杭州出差一周。"},
            {"role": "user", "content": "如果安排会议，我更希望放在周五下午。"},
            {"role": "assistant", "content": "好的，我会尽量把会议安排在周五下午。"},
        ],
    },
    {
        "user_id": "bob",
        "run_id": "bob-session-01",
        "messages": [
            {"role": "user", "content": "我是 Bob，是一名后端工程师。"},
            {"role": "assistant", "content": "你好 Bob，我记住了你是一名后端工程师。"},
            {"role": "user", "content": "我目前主要使用 Python 和 PostgreSQL。"},
            {"role": "assistant", "content": "明白，你的主要技术栈是 Python 和 PostgreSQL。"},
        ],
    },
    {
        "user_id": "bob",
        "run_id": "bob-session-02",
        "messages": [
            {"role": "user", "content": "我在负责支付服务，接口兼容性对我们很重要。"},
            {"role": "assistant", "content": "明白，你负责支付服务，并且很重视接口兼容性。"},
            {"role": "user", "content": "评审代码时，请优先指出可能破坏现有调用方的改动。"},
            {"role": "assistant", "content": "好的，我会优先检查会影响现有调用方的兼容性问题。"},
        ],
    },
    {
        "user_id": "bob",
        "run_id": "bob-session-03",
        "messages": [
            {"role": "user", "content": "我最近开始学习 Rust，每周二会跑五公里。"},
            {"role": "assistant", "content": "我记住了你在学习 Rust，并且每周二跑五公里。"},
            {"role": "user", "content": "推荐技术资料时，请优先给我带可运行示例的内容。"},
            {"role": "assistant", "content": "好的，我会优先推荐包含可运行示例的技术资料。"},
        ],
    },
    {
        "user_id": "carol",
        "run_id": "carol-session-01",
        "messages": [
            {"role": "user", "content": "我是 Carol，对花生过敏。"},
            {"role": "assistant", "content": "我记住了，你对花生过敏。"},
            {"role": "user", "content": "我也不吃辣，点餐时请避开辛辣食物。"},
            {"role": "assistant", "content": "好的，我会同时记住你不吃辣。"},
        ],
    },
    {
        "user_id": "carol",
        "run_id": "carol-session-02",
        "messages": [
            {"role": "user", "content": "午餐我通常优先选择素食。"},
            {"role": "assistant", "content": "明白了，你午餐通常优先选择素食。"},
            {"role": "user", "content": "我不喝含糖饮料，通常只喝无糖茶或气泡水。"},
            {"role": "assistant", "content": "好的，我会记住你不喝含糖饮料。"},
        ],
    },
    {
        "user_id": "carol",
        "run_id": "carol-session-03",
        "messages": [
            {"role": "user", "content": "我转到了数据分析团队，主要使用 SQL 和 Tableau。"},
            {"role": "assistant", "content": "我记住了，你在数据分析团队使用 SQL 和 Tableau。"},
            {"role": "user", "content": "工作上的非紧急消息，请尽量通过邮件联系我。"},
            {"role": "assistant", "content": "好的，工作上的非紧急事项我会优先通过邮件联系你。"},
        ],
    },
    {
        "user_id": "david",
        "run_id": "david-session-01",
        "messages": [
            {"role": "user", "content": "我是 David，正在学习日语。"},
            {"role": "assistant", "content": "你好 David，我记住了你正在学习日语。"},
            {"role": "user", "content": "我计划明年三月去东京旅行。"},
            {"role": "assistant", "content": "明白，你计划明年三月去东京旅行。"},
        ],
    },
    {
        "user_id": "david",
        "run_id": "david-session-02",
        "messages": [
            {"role": "user", "content": "我准备参加明年七月的日语 N4 考试。"},
            {"role": "assistant", "content": "我记住了，你准备参加明年七月的日语 N4 考试。"},
            {"role": "user", "content": "我现在主要通过播客练习听力。"},
            {"role": "assistant", "content": "好的，你目前主要通过播客练习日语听力。"},
        ],
    },
    {
        "user_id": "david",
        "run_id": "david-session-03",
        "messages": [
            {"role": "user", "content": "去东京时我想重点参观博物馆和小型书店。"},
            {"role": "assistant", "content": "明白，你在东京会重点参观博物馆和小型书店。"},
            {"role": "user", "content": "推荐旅行路线时，请少安排人多拥挤的景点。"},
            {"role": "assistant", "content": "好的，我会尽量推荐人流较少、行程宽松的路线。"},
        ],
    },
    {
        "user_id": "emma",
        "run_id": "emma-session-01",
        "messages": [
            {"role": "user", "content": "我是 Emma，通常晚上十一点前睡觉。"},
            {"role": "assistant", "content": "你好 Emma，我记住了你的作息时间。"},
            {"role": "user", "content": "如果需要联系我，请尽量在上午安排会议。"},
            {"role": "assistant", "content": "好的，我会尽量把会议安排在上午。"},
        ],
    },
    {
        "user_id": "emma",
        "run_id": "emma-session-02",
        "messages": [
            {"role": "user", "content": "我正在准备一月份的产品发布。"},
            {"role": "assistant", "content": "我记住了，你正在准备一月份的产品发布。"},
            {"role": "user", "content": "沟通项目进展时，请给我简洁的书面总结。"},
            {"role": "assistant", "content": "好的，我会用简洁的书面形式总结项目进展。"},
        ],
    },
    {
        "user_id": "emma",
        "run_id": "emma-session-03",
        "messages": [
            {"role": "user", "content": "我最近开始每周日游泳。"},
            {"role": "assistant", "content": "我记住了，你最近每周日都会游泳。"},
            {"role": "user", "content": "安排周末活动时，请避开周日上午。"},
            {"role": "assistant", "content": "好的，我会避免在周日上午安排活动。"},
        ],
    },
]


