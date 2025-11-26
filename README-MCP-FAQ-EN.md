# TrendRadar MCP Tool FAQ

> An AI Prompting Guide - How to Use the News Trend Analysis Tools Through Conversation

## ⚙️ Default Settings Explained (Important!)

The following optimization strategies are used by default, primarily to save on AI token consumption:

| Default Setting | Explanation | How to Adjust |
|---|---|---|
| **Limited Count** | Returns 50 news items by default | Say "return the top 10" or "give me 100" in your conversation |
| **Time Range** | Queries today's data by default | Say "query yesterday," "last week," or "from January 1 to 7" |
| **URL Links** | Does not return links by default (saves ~160 tokens/item) | Say "I need the links" or "include URLs" |
| **Keyword List** | Does not filter news using `frequency_words.txt` by default | Only used when calling the "trending topics" tool |

**⚠️ Important:** The choice of AI model directly impacts the tool's performance. A smarter AI will result in more accurate tool calls. When you lift the above restrictions, such as expanding a query from today to a week, you must have a week's worth of local data. Additionally, token consumption may increase significantly (it's only a possibility, for instance, if you query "analyze the trend of 'Apple' over the last week" and there's little news about Apple, the token usage might be low).

**💡 Tip:** When you say "last 7 days," the AI will automatically calculate the corresponding date range (e.g., 2025-10-18 to 2025-10-25) and pass it to the tool.

## 💰 AI Models

Here, I'll use the **Siliconflow** platform as an example, which offers a variety of large models. Throughout the development and testing of this project, I used this platform for much of the feature testing and validation.

### 📊 Registration Comparison

| Registration Method | Direct Registration without Invitation Link | Registration with Invitation Link |
|:---:|:---:|:---:|
| Registration Link | [siliconflow.cn](https://cloud.siliconflow.cn) | [Invitation Link](https://cloud.siliconflow.cn/i/fqnyVaIU) |
| Free Credits | 0 tokens | **20 million tokens** (≈$2) |
| Additional Benefits | ❌ | ✅ The inviter also receives 20 million tokens |

> 💡 **Tip:** The free credits above should allow for **over 200 queries**.

### 🚀 Quick Start

#### 1️⃣ Register and Get API Key

1. Complete the registration using the link above.
2. Visit the [API Key Management Page](https://cloud.siliconflow.cn/me/account/ak).
3. Click "Create API Key."
4. Copy the generated key (please keep it safe).

#### 2️⃣ Configure in Cherry Studio

1. Open **Cherry Studio**.
2. Go to "Model Service" settings.
3. Find "Siliconflow."
4. Paste the copied key into the **[API Key]** input box.
5. Ensure the checkbox in the top right is turned on and shows **green** ✅.

---

### ✨ Configuration Complete!

You can now start using the project and enjoy stable, fast AI services!

After your first test query, immediately check your usage on the [Siliconflow Billing Page](https://cloud.siliconflow.cn/me/bills) to get an estimate of your consumption.

## Basic Queries

### Q1: How to view the latest news?

**You can ask:**
- "Show me the latest news"
- "Query today's trending news"
- "Get the latest 10 news items from Zhihu and Weibo"
- "View the latest news, including links"

**Tool called:** `get_latest_news`

**Tool's return behavior:**
- The MCP tool returns the latest 50 news items from all platforms to the AI.
- URLs are not included (to save tokens).

**AI's display behavior (Important):**
- ⚠️ **The AI will usually summarize** and show only a portion of the news (e.g., top 10-20).
- ✅ If you want to see all 50, you must explicitly ask: "show all news" or "list all 50 items in full."
- 💡 This is the natural behavior of the AI model, not a limitation of the tool.

**Adjustable parameters:**
- Specify platforms: e.g., "only look at Zhihu"
- Adjust the number: e.g., "return the top 20"
- Include links: e.g., "I need the links"
- **Request full display:** e.g., "show everything, do not summarize"

---

### Q2: How to query news for a specific date?

**You can ask:**
- "Query yesterday's news"
- "Show me the news from Zhihu 3 days ago"
- "What was the news on 2025-10-10"
- "News from last Monday"
- "Show me the latest news" (automatically queries today)

**Tool called:** `get_news_by_date`

**Supported date formats:**
- Relative dates: today, yesterday, the day before, 3 days ago
- Weekdays: last Monday, this Wednesday
- Absolute dates: 2025-10-10, October 10

**Tool's return behavior:**
- Automatically queries today if no date is specified (to save tokens).
- The MCP tool returns 50 news items from all platforms to the AI.
- URLs are not included.

**AI's display behavior (Important):**
- ⚠️ **The AI will usually summarize** and show only a portion of the news (e.g., top 10-20).
- ✅ If you want to see everything, you must explicitly ask: "show all news, do not summarize."

---

### Q3: How to check the frequency statistics of my followed topics?

**You can ask:**
- "How many times did my followed words appear today"
- "Show me which of my followed words are the most popular"
- "Analyze the frequency of the followed words in `frequency_words.txt`"

**Tool called:** `get_trending_topics`

**Important note:**
- This tool **does not** automatically extract trending topics from the news.
- Instead, it analyzes the **personal keywords** you have set in `config/frequency_words.txt`.
- This is a **customizable** list that you can modify based on your interests.

---

## Search and Retrieval

### Q4: How to search for news containing a specific keyword?

**You can ask:**
- "Search for news containing 'artificial intelligence'"
- "Find reports about 'Tesla price cut'"
- "Search for news related to Musk and return the top 20"
- "Find news about 'iPhone 16' from the last 7 days"
- "Find news related to 'Tesla' from January 1 to 7, 2025"
- "Find the link for the 'iPhone 16 launch' news"

**Tool called:** `search_news`

**Tool's return behavior:**
- Uses keyword-based search mode.
- Searches today's data by default.
- The AI automatically converts relative times like "last 7 days" or "last week" into specific date ranges.
- The MCP tool returns a maximum of 50 results to the AI.
- URLs are not included.

**AI's display behavior (Important):**
- ⚠️ **The AI will usually summarize** and show only a portion of the search results.
- ✅ If you want to see everything, you must explicitly ask: "show all search results."

**Adjustable parameters:**
- Specify a time range:
  - Relative: "search the last week" (AI calculates the date)
  - Absolute: "search from January 1 to 7, 2025"
- Specify platforms: e.g., "only search Zhihu"
- Adjust sorting: e.g., "sort by weight"
- Include links: e.g., "I need the links"

**Example conversation:**
```
User: Search for news about "AI breakthrough" from the last 7 days.
AI: (automatically calculates: date_range={"start": "2025-10-18", "end": "2025-10-25"})

User: Find reports on "Tesla" from January 2025.
AI: (date_range={"start": "2025-01-01", "end": "2025-01-31"})
```

---

### Q5: How to find related historical news?

**You can ask:**
- "Find news related to 'AI breakthrough' from yesterday"
- "Search for historical reports about 'Tesla' from last week"
- "Find news related to 'ChatGPT' from last month"
- "Show me historical news related to the 'iPhone launch event'"

**Tool called:** `search_related_news_history`

**Tool's return behavior:**
- Searches yesterday's data.
- Similarity threshold of 0.4.
- The MCP tool returns a maximum of 50 results to the AI.
- URLs are not included.

**AI's display behavior (Important):**
- ⚠️ **The AI will usually summarize** and show only a portion of the related news.
- ✅ If you want to see everything, you must explicitly ask: "show all related news."

---

## Trend Analysis

### Q6: How to analyze the popularity trend of a topic?

**You can ask:**
- "Analyze the popularity trend of 'artificial intelligence' over the last week"
- "See if the 'Tesla' topic was a flash in the pan or a sustained trend"
- "Detect any suddenly viral topics from today"
- "Predict what the next hot topics might be"
- "Analyze the lifecycle of 'Bitcoin' in December 2024"

**Tool called:** `analyze_topic_trend`

**Tool's return behavior:**
- Supports multiple analysis modes: popularity trend, lifecycle, anomaly detection, prediction.
- The AI automatically converts relative times like "last week" into specific date ranges.
- Analyzes the last 7 days of data by default.
- Statistics are aggregated at a daily granularity.

**AI's display behavior:**
- Will usually show the trend analysis results and a chart.
- The AI may summarize key findings.

**Example conversation:**
```
User: Analyze the lifecycle of 'artificial intelligence' over the last week.
AI: (automatically calculates: date_range={"start": "2025-10-18", "end": "2025-10-25"})

User: See if 'Bitcoin' was a flash in the pan or a sustained trend in December 2024.
AI: (date_range={"start": "2024-12-01", "end": "2024-12-31"})
```

---

## Data Insights

### Q7: How to compare the attention given to a topic across different platforms?

**You can ask:**
- "Compare the attention given to the 'artificial intelligence' topic across various platforms"
- "See which platform updates most frequently"
- "Analyze which keywords often appear together"

**Tool called:** `analyze_data_insights`

**Three insight modes:**

| Mode | Function | Example Query |
|---|---|---|
| **Platform Comparison** | Compares attention across platforms | "Compare the attention to 'AI' across platforms" |
| **Activity Statistics** | Analyzes platform publishing frequency | "See which platform updates most frequently" |
| **Keyword Co-occurrence** | Analyzes keyword associations | "Which keywords often appear together" |

**Tool's return behavior:**
- Platform comparison mode.
- Analyzes today's data.
- Minimum frequency for keyword co-occurrence is 3.

**AI's display behavior:**
- Will usually show the analysis results and statistical data.
- The AI may summarize the insights.

---

## Sentiment Analysis

### Q8: How to analyze the sentiment of news?

**You can ask:**
- "Analyze the sentiment of today's news"
- "See if the news about 'Tesla' is positive or negative"
- "Analyze the sentiment towards 'artificial intelligence' on each platform"
- "Check the sentiment of 'Bitcoin' over the last week, selecting the top 20 most important articles"

**Tool called:** `analyze_sentiment`

**Tool's return behavior:**
- Analyzes today's data.
- The MCP tool returns a maximum of 50 news items to the AI.
- Sorted by weight (prioritizing important news).
- URLs are not included.

**AI's display behavior (Important):**
- ⚠️ This tool returns an **AI prompt**, not a direct sentiment analysis result.
- The AI will generate a sentiment analysis report based on the prompt.
- It will usually show the sentiment distribution, key findings, and representative news articles.

**Adjustable parameters:**
- Specify a topic: e.g., "about 'Tesla'"
- Specify a time: e.g., "last week"
- Adjust the number: e.g., "return the top 20"

---

### Q9: How to find similar news reports?

**You can ask:**
- "Find news similar to 'Tesla price cut'"
- "Find similar reports about the iPhone launch"
- "See if there are any reports similar to this news"
- "Find similar news, I need the links"

**Tool called:** `find_similar_news`

**Tool's return behavior:**
- Similarity threshold of 0.6.
- The MCP tool returns a maximum of 50 results to the AI.
- URLs are not included.

**AI's display behavior (Important):**
- ⚠️ **The AI will usually summarize** and show only a portion of the similar news.
- ✅ If you want to see everything, you must explicitly ask: "show all similar news."

---

### Q10: How to generate a daily or weekly summary of hot topics?

**You can ask:**
- "Generate a summary report of today's news"
- "Give me a summary of this week's hot topics"
- "Generate a news analysis report for the past 7 days"

**Tool called:** `generate_summary_report`

**Report types:**
- Daily summary: Summarizes the hot news of the day.
- Weekly summary: Summarizes the hot trends of the week.

---

## System Management

### Q11: How to view the system configuration?

**You can ask:**
- "View the current system configuration"
- "Show me the content of the configuration file"
- "What are the available platforms?"
- "What is the current weight configuration?"

**Tool called:** `get_current_config`

**Queryable information:**
- List of available platforms
- Crawler configuration (request interval, timeout settings)
- Weight configuration (rank weight, frequency weight)
- Notification configuration (DingTalk, WeChat)

---

### Q12: How to check the system's operational status?

**You can ask:**
- "Check the system status"
- "Is the system running normally?"
- "When was the last crawl?"
- "How many days of historical data are there?"

**Tool called:** `get_system_status`

**Returned information:**
- System version and status
- Last crawl time
- Number of days of historical data
- Health check results

---

### Q13: How to manually trigger a crawl task?

**You can ask:**
- "Please crawl the current news from Toutiao" (temporary query)
- "Help me crawl the latest news from Zhihu and Weibo and save it" (persistent)
- "Trigger a crawl and save the data" (persistent)
- "Get real-time data from 36Kr without saving" (temporary query)

**Tool called:** `trigger_crawl`

**Two modes:**

| Mode | Purpose | Example |
|---|---|---|
| **Temporary Crawl** | Returns data without saving | "Crawl the news from Toutiao" |
| **Persistent Crawl** | Saves to the `output` folder | "Crawl and save the news from Zhihu" |

**Tool's return behavior:**
- Temporary crawl mode (does not save).
- Crawls all platforms.
- URLs are not included.

**AI's display behavior (Important):**
- ⚠️ **The AI will usually summarize the crawl results** and show only a portion of the news.
- ✅ If you want to see everything, you must explicitly ask: "show all crawled news."

**Adjustable parameters:**
- Specify platforms: e.g., "only crawl Zhihu"
- Save data: say "and save" or "save to local"
- Include links: say "I need the links"

---

## 💡 Usage Tips

### 1. How to make the AI show all data instead of summarizing?

**Background:** Sometimes the AI will automatically summarize data and only show a portion of the content, even if the tool returned the full 50 items.

**If the AI still summarizes, you can:**
- **Method 1 - Be explicit:** "Please show all news, do not summarize."
- **Method 2 - Specify the number:** "Show all 50 news items."
- **Method 3 - Question the behavior:** "Why did you only show 15? I want to see all of them."
- **Method 4 - State it upfront:** "Query today's news and show all results in full."

**Note:** The AI may still adjust its display based on the context.

### 2. How to combine multiple tools?

**Example: In-depth analysis of a topic**
1. First, search: "Search for news related to 'artificial intelligence'."
2. Then, analyze the trend: "Analyze the popularity trend of 'artificial intelligence'."
3. Finally, analyze the sentiment: "Analyze the sentiment of 'artificial intelligence' news."

**Example: Tracking an event**
1. Check the latest: "Query today's news about 'iPhone'."
2. Find historical context: "Find historical news related to 'iPhone' from last week."
3. Find similar reports: "Find news similar to the 'iPhone launch event'."
