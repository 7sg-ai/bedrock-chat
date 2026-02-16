import sys

sys.path.insert(0, ".")
import unittest

from app.repositories.common import RecordNotFoundError
from app.repositories.custom_bot import (
    alias_exists,
    delete_alias_by_id,
    delete_bot_by_id,
    find_bot_by_id,
    store_bot,
    update_bot_shared_status,
)
from app.routes.schemas.admin import (
    PushBotInput,
    PushBotInputPinned,
    PushBotInputUnpinned,
)
from app.routes.schemas.bot import (
    AllVisibilityInput,
    PartialVisibilityInput,
    PrivateVisibilityInput,
)
from app.usecases.bot import (
    fetch_all_bots,
    fetch_all_pinned_bots,
    fetch_bot,
    fetch_bot_summary,
    issue_presigned_url,
    modify_bot_visibility,
    modify_pinning_status,
    modify_star_status,
    remove_bot_by_id,
)
from tests.test_repositories.utils.bot_factory import (
    create_test_partial_shared_bot,
    create_test_pinned_partial_share_bot,
    create_test_pinned_public_bot,
    create_test_private_bot,
    create_test_public_bot,
)
from tests.test_usecases.utils.user_factory import (
    create_test_admin_user,
    create_test_user,
    delete_cognito_user,
    store_user_in_cognito,
)


class TestIssuePresignedUrl(unittest.TestCase):
    def test_issue_presigned_url(self):
        user = create_test_user("test_user")
        url = issue_presigned_url(
            user, "test_bot", "test_file", content_type="image/png"
        )
        self.assertEqual(type(url), str)
        self.assertTrue(url.startswith("https://"))


class TestModifyBotVisibility(unittest.TestCase):
    user = create_test_user("user1")

    def setUp(self) -> None:
        self.bot = create_test_private_bot(
            id="1", is_starred=False, owner_user_id="user1"
        )
        store_bot(self.bot)

    def tearDown(self) -> None:
        delete_bot_by_id("user1", "1")

    def test_modify_visibility_to_private(self):
        input_data = PrivateVisibilityInput(target_shared_scope="private")

        modify_bot_visibility(self.user, "1", input_data)
        updated_bot = find_bot_by_id("1")

        self.assertEqual(updated_bot.shared_scope, "private")
        self.assertEqual(updated_bot.shared_status, "unshared")
        self.assertEqual(updated_bot.allowed_cognito_users, [])
        self.assertEqual(updated_bot.allowed_cognito_groups, [])

    def test_modify_visibility_to_partial(self):
        input_data = PartialVisibilityInput(
            target_shared_scope="partial",
            target_allowed_user_ids=["user2", "user3"],
            target_allowed_group_ids=["group1"],
        )

        modify_bot_visibility(self.user, "1", input_data)
        updated_bot = find_bot_by_id("1")

        self.assertEqual(updated_bot.shared_scope, "partial")
        self.assertEqual(updated_bot.shared_status, "shared")
        self.assertEqual(updated_bot.allowed_cognito_users, ["user2", "user3"])
        self.assertEqual(updated_bot.allowed_cognito_groups, ["group1"])

    def test_modify_visibility_to_all(self):
        input_data = AllVisibilityInput(target_shared_scope="all")

        modify_bot_visibility(self.user, "1", input_data)
        updated_bot = find_bot_by_id("1")

        self.assertEqual(updated_bot.shared_scope, "all")
        self.assertEqual(updated_bot.shared_status, "shared")
        self.assertEqual(updated_bot.allowed_cognito_users, [])
        self.assertEqual(updated_bot.allowed_cognito_groups, [])

    def test_modify_visibility_permission_denied(self):
        input_data = PrivateVisibilityInput(target_shared_scope="private")
        user = create_test_user("user2")

        with self.assertRaises(PermissionError) as context:
            modify_bot_visibility(user, "1", input_data)

    def test_cannot_modify_visibility_to_pinned_without_permission(self):
        input_data = AllVisibilityInput(target_shared_scope="all")
        user = create_test_user("user2")

        with self.assertRaises(PermissionError) as context:
            modify_bot_visibility(user, "1", input_data)

    def test_can_modify_visibility_by_admin(self):
        input_data = AllVisibilityInput(target_shared_scope="all")
        user = create_test_admin_user("admin")

        modify_bot_visibility(user, "1", input_data)
        updated_bot = find_bot_by_id("1")

        self.assertEqual(updated_bot.shared_scope, "all")
        self.assertEqual(updated_bot.shared_status, "shared")
        self.assertEqual(updated_bot.allowed_cognito_users, [])
        self.assertEqual(updated_bot.allowed_cognito_groups, [])


class TestModifyPinnedBotVisibilityNarrowing(unittest.TestCase):
    user = create_test_user("user1")

    def setUp(self) -> None:
        self.partial_bot = create_test_pinned_partial_share_bot(
            id="1", is_starred=False, owner_user_id="user1"
        )
        self.public_bot = create_test_pinned_public_bot(
            id="2", is_starred=False, owner_user_id="user1"
        )
        store_bot(self.partial_bot)
        store_bot(self.public_bot)

    def tearDown(self) -> None:
        delete_bot_by_id("user1", "1")
        delete_bot_by_id("user1", "2")

    def test_modify_visibility_pinned_bot_scope_narrowing_to_private(self):
        input_data = PrivateVisibilityInput(target_shared_scope="private")

        with self.assertRaises(ValueError) as context:
            modify_bot_visibility(self.user, "1", input_data)

        with self.assertRaises(ValueError) as context:
            modify_bot_visibility(self.user, "2", input_data)

    def test_modify_visibility_pinned_bot_scope_narrowing_to_partial(self):
        input_data = PartialVisibilityInput(
            target_shared_scope="partial",
            target_allowed_user_ids=["user2", "user3"],
            target_allowed_group_ids=["group1"],
        )

        with self.assertRaises(ValueError) as context:
            modify_bot_visibility(self.user, "2", input_data)


class TestModifyPinningStatus(unittest.TestCase):
    def setUp(self) -> None:
        self.public_bot = create_test_public_bot(