from typing import Any, Dict, List


class UserProfileNode:
    aboutMe: str
    company: str
    countryName: str
    ranking: float
    realName: str
    reputation: float
    school: str
    skillTags: List[str]
    starRating: float
    userAvatar: str
    websites: List[str]

    def __init__(
        self,
        aboutMe: str,
        company: str,
        countryName: str,
        ranking: float,
        realName: str,
        reputation: float,
        school: str,
        skillTags: List[str],
        starRating: float,
        userAvatar: str,
        websites: List[str],
    ) -> None:
        self.aboutMe = aboutMe
        self.company = company
        self.countryName = countryName
        self.ranking = ranking
        self.realName = realName
        self.reputation = reputation
        self.school = school
        self.skillTags = skillTags
        self.starRating = starRating
        self.userAvatar = userAvatar
        self.websites = websites


class UserContributionNode:
    points: float
    questionCount: float
    testcaseCount: float

    def __init__(
        self, points: float, questionCount: float, testcaseCount: float
    ) -> None:
        self.points = points
        self.questionCount = questionCount
        self.testcaseCount = testcaseCount


class UserContestRankingNode:
    attendedContestsCount: float
    globalRanking: float
    rating: float

    def __init__(
        self, attendedContestsCount: float, globalRanking: float, rating: float
    ) -> None:
        self.attendedContestsCount = attendedContestsCount
        self.globalRanking = globalRanking
        self.rating = rating


class ContestNode:
    startTime: float
    title: str

    def __init__(self, startTime: float, title: str) -> None:
        self.startTime = startTime
        self.title = title


class UserContestRankingHistoryNode:
    contest: ContestNode
    ranking: float
    rating: float

    def __init__(self, contest: ContestNode, ranking: float, rating: float) -> None:
        self.contest = contest
        self.ranking = ranking
        self.rating = rating


class Contest:
    userContestRanking: UserContestRankingNode
    userContestRankingHistory: List[UserContestRankingHistoryNode]

    def __init__(
        self,
        userContestRanking: UserContestRankingNode,
        userContestRankingHistory: List[UserContestRankingHistoryNode],
    ) -> None:
        self.userContestRanking = userContestRanking
        self.userContestRankingHistory = userContestRankingHistory


class SubmissionData:
    link: str
    status: str
    language: str
    name: str
    time: str
    memory: str
    runtime: str

    def __init__(
        self,
        link: str,
        status: str,
        language: str,
        name: str,
        time: str,
        memory: str,
        runtime: str,
    ) -> None:
        self.link = link
        self.status = status
        self.language = language
        self.name = name
        self.time = time
        self.memory = memory
        self.runtime = runtime


class UserProblemsSolvedData:
    easy: float
    medium: float
    hard: float
    all: float
    cumulative: float

    def __init__(
        self, easy: float, medium: float, hard: float, all: float, cumulative: float
    ) -> None:
        self.easy = easy
        self.medium = medium
        self.hard = hard
        self.all = all
        self.cumulative = cumulative


class UserComputedData:
    submissions: List[SubmissionData]
    problemsSolved: UserProblemsSolvedData

    def __init__(
        self, submissions: List[SubmissionData], problemsSolved: UserProblemsSolvedData
    ) -> None:
        self.submissions = submissions
        self.problemsSolved = problemsSolved


class SubmissionsCountNode:
    count: float
    difficulty: str
    submissions: float

    def __init__(self, count: float, difficulty: str, submissions: float) -> None:
        self.count = count
        self.difficulty = difficulty
        self.submissions = submissions


class UserSubmitStatsNode:
    acSubmissionNum: List[SubmissionsCountNode]
    totalSubmissionNum: List[SubmissionsCountNode]

    def __init__(
        self,
        acSubmissionNum: List[SubmissionsCountNode],
        totalSubmissionNum: List[SubmissionsCountNode],
    ) -> None:
        self.acSubmissionNum = acSubmissionNum
        self.totalSubmissionNum = totalSubmissionNum


class User:
    exists: bool
    name: str
    link: str
    username: str
    solved: float
    all: float
    profile: UserProfileNode
    contributions: UserContributionNode
    contestData: Contest
    submitStats: UserSubmitStatsNode
    computed: UserComputedData

    def __init__(
        self,
        exists: bool,
        name: str,
        link: str,
        username: str,
        solved: float,
        all: float,
        profile: UserProfileNode,
        contributions: UserContributionNode,
        contestData: Contest,
        submitStats: UserSubmitStatsNode,
        computed: UserComputedData,
    ) -> None:
        self.exists = exists
        self.name = name
        self.link = link
        self.username = username
        self.solved = solved
        self.all = all
        self.profile = profile
        self.contributions = contributions
        self.contestData = contestData
        self.submitStats = submitStats
        self.computed = computed

    @staticmethod
    def NotFound():
        return User(
            exists = False,
            name = None,
            link = None,
            username = None,
            solved = None,
            all = None,
            profile = None,
            contributions = None,
            contestData = None,
            submitStats = None,
            computed = None,
        )


class AllQuestionsNode:
    difficulty: str
    count: float

    def __init__(self, difficulty: str, count: float) -> None:
        self.difficulty = difficulty
        self.count = count


class UserBadgeNode:
    creationDate: str
    displayName: str
    icon: str
    id: str

    def __init__(self, creationDate: str, displayName: str, icon: str, id: str) -> None:
        self.creationDate = creationDate
        self.displayName = displayName
        self.icon = icon
        self.id = id


class BadgeNode:
    icon: str
    name: str

    def __init__(self, icon: str, name: str) -> None:
        self.icon = icon
        self.name = name


class UserNode:
    activeBadge: UserBadgeNode
    badges: List[UserBadgeNode]
    contributions: UserContributionNode
    githubUrl: str
    profile: UserProfileNode
    socialAccounts: List[str]
    submissionsCalendar: str
    submitStats: UserSubmitStatsNode
    upcomingBadges: List[BadgeNode]
    username: str

    def __init__(
        self,
        activeBadge: UserBadgeNode,
        badges: List[UserBadgeNode],
        contributions: UserContributionNode,
        githubUrl: str,
        profile: UserProfileNode,
        socialAccounts: List[str],
        submissionsCalendar: str,
        submitStats: UserSubmitStatsNode,
        upcomingBadges: List[BadgeNode],
        username: str,
    ) -> None:
        self.activeBadge = activeBadge
        self.badges = badges
        self.contributions = contributions
        self.githubUrl = githubUrl
        self.profile = profile
        self.socialAccounts = socialAccounts
        self.submissionsCalendar = submissionsCalendar
        self.submitStats = submitStats
        self.upcomingBadges = upcomingBadges
        self.username = username


class UserProfile:
    allQuestionsCount: List[AllQuestionsNode]
    matchedUser: UserNode

    def __init__(
        self, allQuestionsCount: List[AllQuestionsNode], matchedUser: UserNode
    ) -> None:
        self.allQuestionsCount = allQuestionsCount
        self.matchedUser = matchedUser


class LanguageNode:
    id: float
    name: str
    verboseName: str

    def __init__(self, id: float, name: str, verboseName: str) -> None:
        self.id = id
        self.name = name
        self.verboseName = verboseName


class SubmissionDumpNode:
    lang: str
    statusDisplay: str
    time: str
    title: str
    titleSlug: str
    memory: str
    runtime: str

    def __init__(
        self,
        lang: str,
        statusDisplay: str,
        time: str,
        title: str,
        titleSlug: str,
        memory: str,
        runtime: str,
    ) -> None:
        self.lang = lang
        self.statusDisplay = statusDisplay
        self.time = time
        self.title = title
        self.titleSlug = titleSlug
        self.memory = memory
        self.runtime = runtime


class RecentSubmissionList:
    languageList: List[LanguageNode]
    recentSubmissionList: List[SubmissionDumpNode]

    def __init__(
        self,
        languageList: List[LanguageNode],
        recentSubmissionList: List[SubmissionDumpNode],
    ) -> None:
        self.languageList = languageList
        self.recentSubmissionList = recentSubmissionList


class Context:
    link: str
    query: Dict[str, Any]
    headers: Dict[str, Any]

    def __init__(
        self, link: str, query: Dict[str, Any], headers: Dict[str, Any]
    ) -> None:
        self.link = link
        self.query = query
        self.headers = headers
