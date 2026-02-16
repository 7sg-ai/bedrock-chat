```python
import sys
import unittest

sys.path.insert(0, ".")

from app.repositories.common import RecordNotFoundError
from app.repositories.custom_bot import (
    alias_exists,
    delete_alias_by_id,
    delete_bot_by_id,
    delete_bot_publication,
    find_alias_by_bot_id,
    find_all_published_bots,
    find_bot_by_id,
    find_owned_bots_by_user_id,
    find_pinned_public_bots,
    find_recently_used_bots_by_user_id,
    find_starred_bots_by_user_id,
    remove_alias_last_used_time,
    remove_bot_last_used_time,
    store_alias,
    store_bot,
    update_alias_is_origin_accessible,
    update_alias_last_used_time,
    update_alias_star_status,
    update_bot,
    update_bot_last_used_time,
    update_bot_publication,
    update_bot_shared_status,
    update_bot_star_status,
    update_bot_stats,
    update_knowledge_base_id,
)
from app.repositories.models.custom_bot import (
    ActiveModelsModel,
    AgentModel,
    BotAliasModel,
    ConversationQuickStarterModel,
    GenerationParamsModel,
    KnowledgeModel,
    PlainToolModel,
    ReasoningParamsModel,
)
from app.repositories.models.custom_bot_guardrails import BedrockGuardrailsModel
from app.repositories.models.custom_bot_kb import (
    AnalyzerParamsModel,
    BedrockKnowledgeBaseModel,
    FixedSizeParamsModel,
    OpenSearchParamsModel,
)
from app.repositories.models.custom_bot_kb import (
    SearchParamsModel as SearchParamsModelKB,
)
from app.usecases.bot import fetch_all_bots
from app.utils import get_current_time
from tests.test_repositories.utils.bot_factory import (
    _create_test_bot_model,
    create_test_partial_shared_bot,
    create_test_pinned_public_bot,
    create_test_private_bot,
    create_test_public_bot,
    create_test_published_bot,
)


class TestCustomBotRepository(unittest.TestCase):
    def test_store_and_find_bot(self):
        bot = _create_test_bot_model(
            id="1",
            title="Test Bot",
            description="Test Bot Description",
            instruction="Test Bot Prompt",
            shared_scope="all",
            shared_status="shared",
            is_starred=False,
            owner_user_id="user1",
            knowledge=KnowledgeModel(
                source_urls=["https://aws.amazon.com/"],
                sitemap_urls=["https://aws.amazon.sitemap.xml"],
                filenames=["test.txt"],
                s3_urls=["s3://test-user/test-bot/"],
            ),
            published_api_stack_name="TestApiStack",
            published_api_datetime=1627984879,
            published_api_codebuild_id="TestCodeBuildId",
            display_retrieved_chunks=True,
            conversation_quick_starters=[
                ConversationQuickStarterModel(title="QS title", example="QS example")
            ],
            bedrock_knowledge_base=BedrockKnowledgeBaseModel(
                embeddings_model="titan_v2",
                open_search=OpenSearchParamsModel(
                    analyzer=AnalyzerParamsModel(
                        character_filters=["icu_normalizer"],
                        tokenizer="kuromoji_tokenizer",
                        token_filters=["kuromoji_baseform"],
                    )
                ),
                search_params=SearchParamsModelKB(
                    max_results=20,
                    search_type="hybrid",
                ),
                chunking_configuration=FixedSizeParamsModel(
                    chunking_strategy="fixed_size",
                    max_tokens=2000,
                    overlap_percentage=0,
                ),
                parsing_model="anthropic.claude-3-5-sonnet-v1",
                web_crawling_scope="DEFAULT",
            ),
            bedrock_guardrails=BedrockGuardrailsModel(
                is_guardrail_enabled=True,
                hate_threshold=0,
                insults_threshold=0,
                sexual_threshold=0,
                violence_threshold=0,
                misconduct_threshold=0,
                grounding_threshold=0.0,
                relevance_threshold=0.0,
                guardrail_arn="arn:aws:guardrail",
                guardrail_version="v1",
            ),
        )
        store_bot(bot)

        # Assert bot is stored and reconstructed correctly
        bot = find_bot_by_id("1")
        self.assertEqual(bot.id, "1")
        self.assertEqual(bot.title, "Test Bot")
        self.assertEqual(bot.description, "Test Bot Description")
        self.assertEqual(bot.instruction, "Test Bot Prompt")
        self.assertEqual(bot.create_time, 1627984879.9)
        self.assertEqual(bot.last_used_time, 1627984879.9)
        self.assertEqual(bot.is_starred, False)

        self.assertEqual(bot.generation_params.max_tokens, 2000)
        self.assertEqual(bot.generation_params.top_k, 250)
        self.assertEqual(bot.generation_params.top_p, 0.999)
        self.assertEqual(bot.generation_params.temperature, 0.6)
        self.assertEqual(bot.generation_params.reasoning_params.budget_tokens, 1024)

        self.assertEqual(bot.owner_user_id, "user1")
        self.assertEqual(bot.shared_scope, "all")
        self.assertEqual(bot.shared_status, "shared")
        self.assertEqual(bot.allowed_cognito_users, [])
        self.assertEqual(bot.allowed_cognito_groups, [])

        self.assertEqual(bot.knowledge.source_urls, ["https://aws.amazon.com/"])
        self.assertEqual(bot.knowledge.sitemap_urls, ["https://aws.amazon.sitemap.xml"])
        self.assertEqual(bot.knowledge.filenames, ["test.txt"])
        self.assertEqual(bot.knowledge.s3_urls, ["s3://test-user/test-bot/"])
        self.assertEqual(bot.sync_status, "RUNNING")
        self.assertEqual(bot.sync_status_reason, "reason")
        self.assertEqual(bot.sync_last_exec_id, "")
        self.assertEqual(bot.published_api_stack_name, "TestApiStack")
        self.assertEqual(bot.published_api_datetime, 1627984879)
        self.assertEqual(len(bot.conversation_quick_starters), 1)
        self.assertEqual(bot.conversation_quick_starters[0].title
```