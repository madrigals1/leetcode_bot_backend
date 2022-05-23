import json
from typing import Any, Dict, List, Optional, Union

import jsonpickle


class Picklable:
    def toJSON(self) -> Dict[str, Any]:
        return json.loads(jsonpickle.encode(self))

    @staticmethod
    def fromJSON(json_str):
        return jsonpickle.decode(json_str)

    def get_or_convert(self, value: Union[Any, Dict[str, Any]], expectedType: Any):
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
        contest: Union[ContestNode, Dict[str, Any]],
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
        userContestRanking: Union[UserContestRankingNode, Dict[str, Any]],
        userContestRankingHistory: List[
            Union[UserContestRankingHistoryNode, Dict[str, Any]]
        ] = [],
        *args,
        **kwargs,
    ) -> None:
        self.get_or_convert(userContestRanking, UserContestRankingNode)
        self.userContestRankingHistory = [
            self.get_or_convert(ucrh, UserContestRankingHistoryNode)
            for ucrh in userContestRankingHistory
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
        submissions: List[Union[Dict[str, Any], SubmissionData]],
        problemsSolved: Union[UserProblemsSolvedData, Dict[str, Any]],
        *args,
        **kwargs,
    ) -> None:
        self.submissions = [
            self.get_or_convert(submission, SubmissionData)
            for submission in submissions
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
        acSubmissionNum: List[Union[SubmissionsCountNode, Dict[str, Any]]],
        totalSubmissionNum: List[Union[SubmissionsCountNode, Dict[str, Any]]],
        *args,
        **kwargs,
    ) -> None:
        self.acSubmissionNum = [
            self.get_or_convert(asn, SubmissionsCountNode) for asn in acSubmissionNum
        ]
        self.totalSubmissionNum = [
            self.get_or_convert(tsn, SubmissionsCountNode) for tsn in totalSubmissionNum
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

    def __init__(
        self,
        exists: bool,
        name: str,
        link: str,
        username: str,
        solved: float,
        all: float,
        profile: Union[UserProfileNode, Dict[str, Any]],
        contributions: Union[UserContributionNode, Dict[str, Any]],
        contestData: Union[Contest, Dict[str, Any]],
        submitStats: Union[UserSubmitStatsNode, Dict[str, Any]],
        computed: Union[UserComputedData, Dict[str, Any]],
        languageStats: List[Union[LanguageProblemCount, Dict[str, Any]]],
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
            for languageStat in languageStats
        ]

    @staticmethod
    def NotFound():
        return User(
            exists=False,
            name=None,
            link=None,
            username=None,
            solved=None,
            all=None,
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
        activeBadge: Union[UserBadgeNode, Dict[str, Any]],
        badges: List[Union[UserBadgeNode, Dict[str, Any]]],
        contributions: Union[UserContributionNode, Dict[str, Any]],
        githubUrl: str,
        profile: Union[UserProfileNode, Dict[str, Any]],
        socialAccounts: List[str],
        submissionCalendar: str,
        submitStats: Union[UserSubmitStatsNode, Dict[str, Any]],
        upcomingBadges: List[Union[BadgeNode, Dict[str, Any]]],
        username: str,
        languageProblemCount: List[Union[LanguageProblemCount, Dict[str, Any]]],
        *args,
        **kwargs,
    ) -> None:
        self.activeBadge = self.get_or_convert(activeBadge, UserBadgeNode)
        self.badges = [self.get_or_convert(badge, UserBadgeNode) for badge in badges]
        self.contributions = self.get_or_convert(contributions, UserContributionNode)
        self.githubUrl = githubUrl
        self.profile = self.get_or_convert(profile, UserProfileNode)
        self.socialAccounts = socialAccounts
        self.submissionCalendar = submissionCalendar
        self.submitStats = self.get_or_convert(submitStats, UserSubmitStatsNode)
        self.upcomingBadges = [
            self.get_or_convert(badge, BadgeNode) for badge in upcomingBadges
        ]
        self.username = username
        self.languageProblemCount = [
            self.get_or_convert(lpc, LanguageProblemCount)
            for lpc in languageProblemCount
        ]


class UserProfile(Picklable):
    allQuestionsCount: List[AllQuestionsNode]
    matchedUser: UserNode

    def __init__(
        self,
        allQuestionsCount: List[Dict[str, Any]],
        matchedUser: Dict[str, Any],
        *args,
        **kwargs,
    ) -> None:
        self.allQuestionsCount = [
            self.get_or_convert(aqc, AllQuestionsNode) for aqc in allQuestionsCount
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
        languageList: List[Dict[str, Any]],
        recentSubmissionList: List[Dict[str, Any]],
        *args,
        **kwargs,
    ) -> None:
        self.languageList = [
            self.get_or_convert(language, LanguageNode) for language in languageList
        ]
        self.recentSubmissionList = [
            self.get_or_convert(submission, SubmissionDumpNode)
            for submission in recentSubmissionList
        ]


class Context(Picklable):
    link: str
    query: Dict[str, Any]
    headers: Dict[str, Any]

    def __init__(
        self, link: str, query: Dict[str, Any], headers: Dict[str, Any], *args, **kwargs
    ) -> None:
        self.link = link
        self.query = query
        self.headers = headers
