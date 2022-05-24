from config import constants
from leetcode.graphql.models import Context

graphql_link = f"{constants.LEETCODE_URL}/graphql/"
headers = {"Content-Type": "application/json"}


def get_contest_ranking_context(username: str) -> Context:
    query = {
        "operationName": "getContestRankingData",
        "query": """
            query getContestRankingData($username: String!) {
                userContestRanking(username: $username) {
                    rating
                    __typename
                }
            }
        """,
        "variables": {
            "username": username,
        },
    }

    return Context(link=graphql_link, query=query, headers=headers)


def get_recent_submission_list_context(username: str) -> Context:
    query = {
        "operationName": "getRecentSubmissionList",
        "query": """
            query getRecentSubmissionList($username: String!, $limit: Int) {
                recentSubmissionList(username: $username, limit: $limit) {
                    title
                    titleSlug
                    time
                    statusDisplay
                    lang
                    memory
                    runtime
                    __typename
                }
                languageList {
                    id
                    name
                    verboseName
                    __typename
                }
            }
        """,
        "variables": {
            "username": username,
        },
    }

    return Context(link=graphql_link, query=query, headers=headers)


def get_user_profile_context(username: str) -> Context:
    query = {
        "operationName": "getUserProfile",
        "query": """
            query getUserProfile($username: String!) {
                allQuestionsCount {
                    difficulty
                    count
                    __typename
                }
                matchedUser(username: $username) {
                    username
                    socialAccounts
                    githubUrl
                    contributions {
                        points
                        questionCount
                        testcaseCount
                        __typename
                    }
                    profile {
                        realName
                        websites
                        countryName
                        skillTags
                        company
                        school
                        starRating
                        aboutMe
                        userAvatar
                        reputation
                        ranking
                        __typename
                    }
                    submissionCalendar
                    submitStats {
                        acSubmissionNum {
                            difficulty
                            count
                            submissions
                            __typename
                        }
                        totalSubmissionNum {
                            difficulty
                            count
                            submissions
                            __typename
                        }
                        __typename
                    }
                    badges {
                        id
                        displayName
                        icon
                        creationDate
                        __typename
                    }
                    upcomingBadges {
                        name
                        icon
                        __typename
                    }
                    activeBadge {
                        id
                        __typename
                    }
                    languageProblemCount {
                        languageName
                        problemsSolved
                        __typename
                    }
                    __typename
                }
            }
        """,
        "variables": {
            "username": username,
        },
    }

    return Context(link=graphql_link, query=query, headers=headers)


def get_language_stats_context(username: str) -> Context:
    query = {
        "query": """
            query languageStats($username: String!) {
                matchedUser(username: $username) {
                    languageProblemCount {
                        languageName
                        problemsSolved
                    }
                }
            }
        """,
        "variables": {
            "username": username,
        },
    }

    return Context(link=graphql_link, query=query, headers=headers)
