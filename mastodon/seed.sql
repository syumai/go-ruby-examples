-- Synthetic local records for the offline public timeline.
INSERT INTO accounts(id, username, display_name, created_at, updated_at)
  VALUES (1, 'gruby', 'go-ruby', CURRENT_TIMESTAMP, CURRENT_TIMESTAMP);
INSERT INTO users(id, account_id, email, confirmed_at, created_at, updated_at)
  VALUES (1, 1, 'gruby@example.invalid', CURRENT_TIMESTAMP, CURRENT_TIMESTAMP, CURRENT_TIMESTAMP);
INSERT INTO account_stats(account_id, statuses_count, created_at, updated_at)
  VALUES (1, 1, CURRENT_TIMESTAMP, CURRENT_TIMESTAMP);
INSERT INTO statuses(id, account_id, text, language, visibility, local, created_at, updated_at)
  VALUES (1, 1, 'Hello from Mastodon running on gruby!', 'en', 0, 1, CURRENT_TIMESTAMP, CURRENT_TIMESTAMP);
INSERT INTO status_stats(status_id, created_at, updated_at)
  VALUES (1, CURRENT_TIMESTAMP, CURRENT_TIMESTAMP);
INSERT INTO status_trends(status_id, account_id, allowed, language, rank, score)
  VALUES (1, 1, 1, 'en', 1, 10.0);
INSERT INTO statuses(id, account_id, text, language, visibility, local, reply,
                     in_reply_to_id, in_reply_to_account_id, created_at, updated_at)
  VALUES (2, 1, 'This reply is served by the same executable.', 'en', 0, 1, 1,
          1, 1, CURRENT_TIMESTAMP, CURRENT_TIMESTAMP);
INSERT INTO status_stats(status_id, created_at, updated_at)
  VALUES (2, CURRENT_TIMESTAMP, CURRENT_TIMESTAMP);
UPDATE status_stats SET replies_count = 1 WHERE status_id = 1;
UPDATE account_stats SET statuses_count = 2 WHERE account_id = 1;
