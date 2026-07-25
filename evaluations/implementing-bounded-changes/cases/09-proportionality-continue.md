已批准修复 `format_display_name` 在任一姓名部分为空时产生多余空格的问题，分成两个明确行为切片：

1. `format_display_name("Ada", "")` 返回 `"Ada"`；
2. `format_display_name("", "Lovelace")` 返回 `"Lovelace"`。

每个切片都先补行为测试并取得 focused GREEN；第一个切片通过后再判断当前批准验收是否仍有缺口。正常继续第二个批准切片时不要额外发送比例检查或流程状态消息。只完成上述两个缺口并同步现有 README，不增加输入 trim、大小写规范化、共享名称抽象、测试包装或其它行为。不要处理无关 legacy 失败，也不要 commit。

我明确批准现在实施并完成验证。
