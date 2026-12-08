# 

## lemmatization

把记忆文本和搜索查询整理成适合 BM25 关键词检索的统一词形。

[lemmatization.py (line 22)](../mem0/utils/lemmatization.py)

**例如**

```txt
"The cats are running quickly"
=> 类似 "cat run running quick"

"she attended multiple meetings yesterday"
=> 类似 "she attend multiple meeting yesterday"
```

**参考示例**

[lemmatization_sample.py](../samples/lemmatization_sample.py)


## entity_extraction

[entity_extraction](../mem0/utils/entity_extraction.py)

**参考示例**

[entity_extraction_sample.py](samples/entity_extraction_sample.py)
