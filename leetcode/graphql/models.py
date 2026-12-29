from typing import Any, Dict, List, Optional, Union

D = Dict[str, Any]


def _to_plain(value: Any) -> Any:
    if isinstance(value, Picklable):
        return {k: _to_plain(v) for k, v in value.__dict__.items()}
    if isinstance(value, list):
        return [_to_plain(item) for item in value]
    if isinstance(value, dict):
        return {k: _to_plain(v) for k, v in value.items()}
    return value


class Picklable:
    def toJSON(self) -> D:
        return _to_plain(self)

    def get_or_convert(self, value: Union[Any, D], expectedType: Any):
        if type(value) == dict:
            return expectedType(**value)
        return value


class UserProfileNode(Picklable):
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
        *args,
        **kwargs,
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


class UserContributionNode(Picklable):
    points: float
    questionCount: float
    testcaseCount: float

    def __init__(
        self,
        points: float,
        questionCount: float,
        testcaseCount: float,
        *args,
        **kwargs,
    ) -> None:
        self.points = points
        self.questionCount = questionCount
        self.testcaseCount = testcaseCount


class UserContestRankingNode(Picklable):
    attendedContestsCount: int
    globalRanking: int
    rating: float

    def __init__(
        self,
        attendedContestsCount: int = 0,
        globalRanking: int = 0,
        rating: float = 0,
        *args,
        **kwargs,
    ) -> None:
        self.attendedContestsCount = attendedContestsCount
        self.globalRanking = globalRanking
        self.rating = rating


class ContestNode(Picklable):
    startTime: float
    title: str

    def __init__(self, startTime: float, title: str, *args, **kwargs) -> None:
        self.startTime = startTime
        self.title = title


class UserContestRankingHistoryNode(Picklable):
    contest: ContestNode
    ranking: float
    rating: float

    def __init__(
        self,
        contest: Union[ContestNode, D],
        ranking: float,
        rating: float,
        *args,
        **kwargs,
    ) -> None:
        self.contest = self.get_or_convert(contest, ContestNode)

        self.ranking = ranking
        self.rating = rating


class Contest(Picklable):
    userContestRanking: UserContestRankingNode
    userContestRankingHistory: List[UserContestRankingHistoryNode]

    def __init__(
        self,
        userContestRanking: Union[UserContestRankingNode, D],
        userContestRankingHistory: List[Union[UserContestRankingHistoryNode, D]] = [],
        *args,
        **kwargs,
    ) -> None:
        self.get_or_convert(userContestRanking, UserContestRankingNode)
        self.userContestRankingHistory = [
            self.get_or_convert(ucrh, UserContestRankingHistoryNode)
            for ucrh in userContestRankingHistory or []
        ]


class SubmissionData(Picklable):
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
        *args,
        **kwargs,
    ) -> None:
        self.link = link
        self.status = status
        self.language = language
        self.name = name
        self.time = time
        self.memory = memory
        self.runtime = runtime


class UserProblemsSolvedData(Picklable):
    easy: float
    medium: float
    hard: float
    all: float
    cumulative: float

    def __init__(
        self,
        easy: float,
        medium: float,
        hard: float,
        all: float,
        cumulative: float,
        *args,
        **kwargs,
    ) -> None:
        self.easy = easy
        self.medium = medium
        self.hard = hard
        self.all = all
        self.cumulative = cumulative


class UserComputedData(Picklable):
    submissions: List[SubmissionData]
    problemsSolved: UserProblemsSolvedData

    def __init__(
        self,
        submissions: List[Union[SubmissionData, D]],
        problemsSolved: Union[UserProblemsSolvedData, D],
        *args,
        **kwargs,
    ) -> None:
        self.submissions = [
            self.get_or_convert(submission, SubmissionData)
            for submission in submissions or []
        ]
        self.problemsSolved = self.get_or_convert(
            problemsSolved, UserProblemsSolvedData
        )


class SubmissionsCountNode(Picklable):
    count: float
    difficulty: str
    submissions: float

    def __init__(
        self,
        count: float,
        difficulty: str,
        submissions: float,
        *args,
        **kwargs,
    ) -> None:
        self.count = count
        self.difficulty = difficulty
        self.submissions = submissions


class UserSubmitStatsNode(Picklable):
    acSubmissionNum: List[SubmissionsCountNode]
    totalSubmissionNum: List[SubmissionsCountNode]

    def __init__(
        self,
        acSubmissionNum: List[Union[SubmissionsCountNode, D]],
        totalSubmissionNum: List[Union[SubmissionsCountNode, D]],
        *args,
        **kwargs,
    ) -> None:
        self.acSubmissionNum = [
            self.get_or_convert(asn, SubmissionsCountNode)
            for asn in acSubmissionNum or []
        ]
        self.totalSubmissionNum = [
            self.get_or_convert(tsn, SubmissionsCountNode)
            for tsn in totalSubmissionNum or []
        ]


class LanguageProblemCount(Picklable):
    languageName: str
    problemsSolved: int

    def __init__(self, languageName: str, problemsSolved: int, *args, **kwargs) -> None:
        self.languageName = languageName
        self.problemsSolved = problemsSolved


class User(Picklable):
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
    languageStats: List[LanguageProblemCount]
    submissionCalendar: str

    def __init__(
        self,
        exists: bool,
        name: str,
        link: str,
        username: str,
        solved: float,
        all: float,
        profile: Union[UserProfileNode, D],
        contributions: Union[UserContributionNode, D],
        contestData: Union[Contest, D],
        submitStats: Union[UserSubmitStatsNode, D],
        computed: Union[UserComputedData, D],
        languageStats: List[Union[LanguageProblemCount, D]],
        submissionCalendar: str = "",
        *args,
        **kwargs,
    ) -> None:
        self.exists = exists
        self.name = name
        self.link = link
        self.username = username
        self.solved = solved
        self.all = all
        self.profile = self.get_or_convert(profile, UserProfileNode)
        self.contributions = self.get_or_convert(contributions, UserContributionNode)
        self.contestData = self.get_or_convert(contestData, Contest)
        self.submitStats = self.get_or_convert(submitStats, UserSubmitStatsNode)
        self.computed = self.get_or_convert(computed, UserComputedData)
        self.languageStats = [
            self.get_or_convert(languageStat, LanguageProblemCount)
            for languageStat in languageStats or []
        ]
        self.submissionCalendar = submissionCalendar or ""

    @staticmethod
    def NotFound():
        return User(
            exists=False,
            name=None,
            link=None,
            username=None,
            solved=0,
            all=0,
            profile=None,
            contributions=None,
            contestData=None,
            submitStats=None,
            computed=None,
            languageStats=None,
        )


class AllQuestionsNode(Picklable):
    difficulty: str
    count: float

    def __init__(self, difficulty: str, count: float, *args, **kwargs) -> None:
        self.difficulty = difficulty
        self.count = count


class UserBadgeNode(Picklable):
    id: str
    creationDate: Optional[str]
    displayName: Optional[str]
    icon: Optional[str]

    def __init__(
        self,
        id: str,
        creationDate: str = None,
        displayName: str = None,
        icon: str = None,
        *args,
        **kwargs,
    ) -> None:
        self.id = id
        self.creationDate = creationDate
        self.displayName = displayName
        self.icon = icon


class BadgeNode(Picklable):
    icon: str
    name: str

    def __init__(self, icon: str, name: str, *args, **kwargs) -> None:
        self.icon = icon
        self.name = name


class UserNode(Picklable):
    activeBadge: Optional[UserBadgeNode]
    badges: List[UserBadgeNode]
    contributions: UserContributionNode
    githubUrl: str
    profile: UserProfileNode
    socialAccounts: List[str]
    submissionCalendar: str
    submitStats: UserSubmitStatsNode
    upcomingBadges: List[BadgeNode]
    username: str
    languageProblemCount: List[LanguageProblemCount]

    def __init__(
        self,
        activeBadge: Union[UserBadgeNode, D],
        badges: List[Union[UserBadgeNode, D]],
        contributions: Union[UserContributionNode, D],
        githubUrl: str,
        profile: Union[UserProfileNode, D],
        socialAccounts: List[str],
        submissionCalendar: str,
        submitStats: Union[UserSubmitStatsNode, D],
        upcomingBadges: List[Union[BadgeNode, D]],
        username: str,
        languageProblemCount: List[Union[LanguageProblemCount, D]],
        *args,
        **kwargs,
    ) -> None:
        self.activeBadge = self.get_or_convert(activeBadge, UserBadgeNode)
        self.badges = [
            self.get_or_convert(badge, UserBadgeNode) for badge in badges or []
        ]
        self.contributions = self.get_or_convert(contributions, UserContributionNode)
        self.githubUrl = githubUrl
        self.profile = self.get_or_convert(profile, UserProfileNode)
        self.socialAccounts = socialAccounts
        self.submissionCalendar = submissionCalendar
        self.submitStats = self.get_or_convert(submitStats, UserSubmitStatsNode)
        self.upcomingBadges = [
            self.get_or_convert(badge, BadgeNode) for badge in upcomingBadges or []
        ]
        self.username = username
        self.languageProblemCount = [
            self.get_or_convert(lpc, LanguageProblemCount)
            for lpc in languageProblemCount or []
        ]


class UserProfile(Picklable):
    allQuestionsCount: List[AllQuestionsNode]
    matchedUser: UserNode

    def __init__(
        self,
        allQuestionsCount: List[Union[AllQuestionsNode, D]],
        matchedUser: Union[UserNode, D],
        *args,
        **kwargs,
    ) -> None:
        self.allQuestionsCount = [
            self.get_or_convert(aqc, AllQuestionsNode)
            for aqc in allQuestionsCount or []
        ]
        self.matchedUser = self.get_or_convert(matchedUser, UserNode)


class LanguageNode(Picklable):
    id: float
    name: str
    verboseName: str

    def __init__(self, id: float, name: str, verboseName: str, *args, **kwargs) -> None:
        self.id = id
        self.name = name
        self.verboseName = verboseName


class SubmissionDumpNode(Picklable):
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
        *args,
        **kwargs,
    ) -> None:
        self.lang = lang
        self.statusDisplay = statusDisplay
        self.time = time
        self.title = title
        self.titleSlug = titleSlug
        self.memory = memory
        self.runtime = runtime


class RecentSubmissionList(Picklable):
    languageList: List[LanguageNode]
    recentSubmissionList: List[SubmissionDumpNode]

    def __init__(
        self,
        languageList: List[Union[LanguageNode, D]],
        recentSubmissionList: List[Union[SubmissionDumpNode, D]],
        *args,
        **kwargs,
    ) -> None:
        self.languageList = [
            self.get_or_convert(language, LanguageNode)
            for language in languageList or []
        ]
        self.recentSubmissionList = [
            self.get_or_convert(submission, SubmissionDumpNode)
            for submission in recentSubmissionList or []
        ]


class Context(Picklable):
    link: str
    query: D
    headers: D

    def __init__(self, link: str, query: D, headers: D, *args, **kwargs) -> None:
        self.link = link
        self.query = query
        self.headers = headers
