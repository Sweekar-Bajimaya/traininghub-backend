# Graph Report - traininghub-backend  (2026-12-02)

## Corpus Check
- 143 files · ~83,600 words
- Verdict: corpus is large enough that graph structure adds value.
- Unclassified: 3 file(s) not represented in the graph (top: (none) 3)

## Summary
- 2639 nodes · 6106 edges · 145 communities (76 shown, 69 thin omitted)
- Extraction: 87% EXTRACTED · 13% INFERRED · 0% AMBIGUOUS · INFERRED: 785 edges (avg confidence: 0.94)
- Token cost: 0 input · 0 output

## Graph Freshness
- Built from commit: `31f85821`
- Run `git rev-parse HEAD` and compare to check if the graph is stale.
- Run `graphify update .` after code changes (no API cost).

## Community Hubs (Navigation)
- .create
- training/services.py
- training/models.py
- Institute
- institutes/api/v1/views.py
- institutes/services.py
- .png
- control_panel/api/v1/views.py
- users/api/v1/serializers.py
- InvitationTests
- RegistrationApiTests
- TrainingTestCase
- AdminInstituteViewSet
- viewsets.py
- AdminInstitutesApiTests
- FilterTests
- Institute model
- AdminEnquiryTests
- PublicTrainingViewSet
- institutes app
- SubmitTests
- .as_
- institutes/api/v1/serializers.py
- review_document
- Training
- institutes/tests/test_api_portal.py
- enquiries/services.py
- CappedLimitOffsetPaginationTests
- slugify.py
- EnquiryNote
- enquiries-status.md
- Product Requirements Document (PRD)
- OtpApiTests
- InstituteCategoriesTests
- HasPlatformPermission
- enquiries/tests/test_api_public.py
- AdminApiTests
- common/validators.py
- training/api/v1/serializers.py
- notify() service (notification.services.notify)
- .url
- DocumentTests
- Location
- Category
- CategoryConstraintTests
- RegistrationTests
- settings/base.py
- AppKeyPermissionTests
- LoadLocationsTests
- PublicInstituteApiTests
- MemberRole
- Notification
- enquiries/api/v1/views.py
- ContactTests
- analytics/api/v1/views.py
- AdminReportTestCase
- validate_phone_number
- EnquiryConstraintTests
- app_key/tests.py
- AdminTrainingsFeaturedAndReviewApiTests
- Notification event registry (registry.EVENTS)
- EnquiryEventTests
- notify
- AdminCategoryApiTests
- Enquiry model (apps/enquiries)
- InstituteProfileSerializer
- register
- EditTests
- load_locations.py
- notification/services.py
- EnforcedEndpointTests
- training app
- InvitationTests
- purge_old
- TooManyRequests
- PortalTestCase
- InstituteTrainingModesTests
- ActionRequiredTests
- LocationModelTests
- LocationTests
- add_location
- NotificationApiTests
- analytics/selectors.py
- Enquiry
- ReportSelectorTests
- User
- create_admin
- InstituteAdminSiteTests
- InstituteSummaryView
- UserConstraintTests
- PortalTrainingRowSerializer
- AuthApiTests
- PortalTrainingSerializer
- InstituteConstraintTests
- InstituteReviewEventTests
- period_range
- DistributedAppKey
- LocationTests
- GalleryTests
- SocialLinkTests
- LocationApiTests
- users/api/v1/views.py
- ActiveAccountJWTAuthentication
- StatusChangeTests
- common/api/v1/views.py
- PublicInstituteViewSet
- PrivateStorage
- InstituteRegistrationSerializer
- is_valid_key
- AdminTrainingViewSet
- 8. Open questions
- PortalTrainingsView
- AdminSerializer
- ListTests
- Dependency: Django 5.2.4
- Dependency: django-q2 1.8.0
- Dependency: django-redis 6.0.0
- Dependency: djangorestframework 3.16.0
- Dev extras: debug toolbar, django-extensions, ipdb, ipython, fabric3, pylint
- TrainingHub Backend System Design (DRAFT v0.6)
- InstituteCoverSerializer
- DynamicFieldsSerializer
- StableOrderingFilter
- helpers.py
- ChangeStatusTests
- UserManager
- AppKeyModelTests
- TrainingConstraintTests
- institute_experience
- update_admin
- BreakdownTests
- delete_training
- AdminReportInstitutesView
- TrendTests
- AdminInstituteListSerializer
- Command
- django_core_cache
- resubmit
- claim
- expire_trainings.py

## God Nodes (most connected - your core abstractions)
1. `Training` - 91 edges
2. `Institute` - 65 edges
3. `InstituteStatus` - 63 edges
4. `Enquiry` - 60 edges
5. `TrainingStatus` - 56 edges
6. `AdminInstitutesApiTests` - 52 edges
7. `RegistrationApiTests` - 49 edges
8. `Role` - 48 edges
9. `DynamicFieldsModelSerializer` - 40 edges
10. `Category` - 38 edges

## Surprising Connections (you probably didn't know these)
- `Decision: PAN/VAT number unique, nine digits, contact telephone optional` --references--> `validate_pan_vat_number()`  [EXTRACTED]
  docs/System Design.md → apps/common/validators.py
- `2.1 Data (`apps/enquiries/models.py`)` --references--> `Enquiry`  [INFERRED]
  docs/enquiries-status.md → apps/enquiries/models.py
- `2.2 Rules (`apps/enquiries/services.py`)` --references--> `submit_enquiry()`  [INFERRED]
  docs/enquiries-status.md → apps/enquiries/services.py
- `2.2 Rules (`apps/enquiries/services.py`)` --references--> `change_status()`  [INFERRED]
  docs/enquiries-status.md → apps/enquiries/services.py
- `4.3 Backend work not done` --references--> `change_status()`  [INFERRED]
  docs/enquiries-status.md → apps/enquiries/services.py

## Import Cycles
- None detected.

## Hyperedges (group relationships)
- **Enquiry milestone alerting: submit/convert services fire thresholds recorded once in the dedupe table** — docs_system_design_submit_enquiry, docs_system_design_change_status, docs_system_design_event_milestone, docs_system_design_notification_milestones, docs_system_design_notificationdedupe, docs_system_design_seats [EXTRACTED 1.00]
- **Notification dispatch pipeline: notify() looks up the registry, writes rows, queues email after commit** — docs_system_design_notify_service, docs_system_design_event_registry, docs_system_design_notification_model, docs_system_design_notificationdedupe, docs_system_design_notification_email_task, docs_system_design_savepoint_isolation [EXTRACTED 1.00]
- **Domain apps that call notify() and resolve their own recipients** — docs_system_design_users_app, docs_system_design_institutes_app, docs_system_design_training_app, docs_system_design_enquiries_app, docs_system_design_notify_service, docs_system_design_recipient_resolution [EXTRACTED 1.00]

## Communities (145 total, 69 thin omitted)

### Community 0 - ".create"
Cohesion: 0.05
Nodes (10): ActionQueryCountTests, AdminApiTests, CoverTests, LifecycleTests, PortalCreateTests, PortalEditTests, PortalPermissionTests, PortalTestCase (+2 more)

### Community 1 - "training/services.py"
Cohesion: 0.07
Nodes (40): TrainingStatus, LearningOutcome, Meta, TrainingContact, TrainingDetail, Meta, TrainingLocation, admin_counts() (+32 more)

### Community 2 - "training/models.py"
Cohesion: 0.08
Nodes (14): duration_q(), prefix_query(), TrainingFilter, Meta, DurationBucket, DurationUnit, StartBucket, TrainingLevel (+6 more)

### Community 3 - "Institute"
Cohesion: 0.15
Nodes (15): AdminInstituteFilter, Meta, ChoiceInFilter, DocumentStatus, InstituteStatus, InstituteType, Institute, Meta (+7 more)

### Community 4 - "institutes/api/v1/views.py"
Cohesion: 0.07
Nodes (18): AcceptInvitationSerializer, GalleryReorderSerializer, AcceptInvitationView, InstituteProfileView, PortalCEOView, PortalContactView, PortalDocumentDownloadView, PortalDocumentViewSet (+10 more)

### Community 5 - "institutes/services.py"
Cohesion: 0.06
Nodes (40): InvitationStatus, InstituteCEO, InstituteGalleryImage, Meta, InstituteInvitation, Meta, InstituteLocation, Meta (+32 more)

### Community 7 - "control_panel/api/v1/views.py"
Cohesion: 0.05
Nodes (33): AdminEnquiryFilter, Meta, AdminTrainingFilter, Meta, AdminDashboardSummarySerializer, AdminDocumentSerializer, Meta, AdminEnquiryListSerializer (+25 more)

### Community 8 - "users/api/v1/serializers.py"
Cohesion: 0.08
Nodes (7): NormalizedEmailSerializer, PasswordChangeSerializer, RegistrationOTPSerializer, RegistrationOTPVerifySerializer, SendOTPSerializer, UserRegistrationSerializer, VerifyOTPSerializer

### Community 11 - "TrainingTestCase"
Cohesion: 0.09
Nodes (6): CreateTests, ExpiryTests, ReviewTests, SubmitTests, TrainingTestCase, TransitionTableTests

### Community 13 - "viewsets.py"
Cohesion: 0.13
Nodes (20): BaseViewSet, CreateListDestroyViewSet, CreateListRetrieveUpdateViewSet, CreateListUpdateDestroyViewSet, CreateListUpdateViewSet, CreateListViewSet, CreateRetrieveUpdateViewSet, CreateRetrieveViewSet (+12 more)

### Community 15 - "FilterTests"
Cohesion: 0.08
Nodes (8): DetailTests, FilterOptionTests, FilterTests, PublicTrainingTestCase, SearchTests, ShiftsAreShownTests, titles(), VisibilityTests

### Community 16 - "Institute model"
Cohesion: 0.12
Nodes (24): Category (two-level tree), common app (shared base classes and reference data), Core entities (section 3), Institute model, Entity: InstituteCEO, Entity: InstituteContact, Entity: InstituteGalleryImage, Entity: InstituteLocation (office) (+16 more)

### Community 17 - "AdminEnquiryTests"
Cohesion: 0.07
Nodes (3): AdminDashboardSummaryTests, AdminEnquiryTests, ControlPanelRoutesTests

### Community 18 - "PublicTrainingViewSet"
Cohesion: 0.09
Nodes (10): CoverSerializer, PortalTrainingListSerializer, Meta, as_options(), PortalTrainingViewSet, PublicTrainingViewSet, transition(), run() (+2 more)

### Community 19 - "institutes app"
Cohesion: 0.12
Nodes (26): Dashboard analytics gap (needs analytics app and view counting), admin/dashboard/summary/ endpoint, admin/enquiries/ read-only monitor, analytics app (planned), Admin audience (Super Admin plus holders of matching manage_* permission, in-app only), Event admin.document_reuploaded, Event admin.institute_verification, Event admin.training_review (+18 more)

### Community 20 - "SubmitTests"
Cohesion: 0.13
Nodes (5): NoteTests, ServiceTestCase, submit(), SubmitTests, SummaryTests

### Community 21 - ".as_"
Cohesion: 0.09
Nodes (4): CEOTests, ProfileTests, StaffTests, SummaryTests

### Community 22 - "institutes/api/v1/serializers.py"
Cohesion: 0.06
Nodes (21): DynamicFieldsModelSerializer, AdminInstituteSerializer, Meta, EnquiryCountsSerializer, GalleryImageSerializer, Meta, InstituteCEOSerializer, Meta (+13 more)

### Community 23 - "review_document"
Cohesion: 0.24
Nodes (3): reupload_document(), review_document(), DocumentEventTests

### Community 24 - "Training"
Cohesion: 0.09
Nodes (14): _event(), institute_activity(), Training, Meta, annotate_institute_public_categories(), annotate_institute_public_counts(), annotate_institute_public_training_modes(), refresh_search_vectors() (+6 more)

### Community 25 - "institutes/tests/test_api_portal.py"
Cohesion: 0.13
Nodes (6): InstituteContact, OTPPurpose, Role, change_password(), _revoke_refresh_tokens(), set_status()

### Community 26 - "enquiries/services.py"
Cohesion: 0.14
Nodes (14): _check_converted_milestone(), _check_intake_milestones(), _claim_phone_slot(), counts(), _fire_highest(), _is_open_duplicate(), _milestone_counts(), _notify_converted() (+6 more)

### Community 27 - "CappedLimitOffsetPaginationTests"
Cohesion: 0.17
Nodes (3): CappedLimitOffsetPagination, CappedLimitOffsetPaginationTests, limit_for()

### Community 29 - "EnquiryNote"
Cohesion: 0.13
Nodes (11): EnquiryNoteSerializer, Meta, PortalEnquiryNoteView, EnquiryNote, Meta, add_note(), 2.1 Data (`apps/enquiries/models.py`), 2.2 Rules (`apps/enquiries/services.py`) (+3 more)

### Community 30 - "enquiries-status.md"
Cohesion: 0.10
Nodes (25): 1. In short, 3. Where the build differs from the prototype, 4.1 Before it works end to end, 4.2 Frontend changes against the prototype, 4.3 Backend work not done, 4.4 Risks and limits to know about, 4.5 Questions still open (numbers as in `docs/System Design.md`, section 8), 4. What needs changes (+17 more)

### Community 31 - "Product Requirements Document (PRD)"
Cohesion: 0.15
Nodes (16): Phase 2: Application (approve/reject/capacity) and learners, Categories: two-level tree with icon and hue, training uses a leaf, My enquiries: browser device token, last 90 days, Open question: do institutes keep enquiries after 90 days, Reviews and ratings out of MVP, Training duration (value + unit, derived weeks) and weekly class slots, Entity: TrainingSession (weekly slot), Workflow: enquiry (planned) (+8 more)

### Community 32 - "OtpApiTests"
Cohesion: 0.09
Nodes (8): RegistrationOtpApiTests, get_otp(), send_otp_email(), send_registration_otp_email(), _deliver_otp(), send_otp_email_task(), send_registration_otp_email_task(), OtpApiTests

### Community 33 - "InstituteCategoriesTests"
Cohesion: 0.21
Nodes (4): entry(), InstituteCategoriesQueryTests, InstituteCategoriesTests, top_level()

### Community 34 - "HasPlatformPermission"
Cohesion: 0.18
Nodes (5): AdminDocumentDownloadView, HasAnyPlatformPermission, HasPlatformPermission, IsInstituteStaff, IsPlatformAdmin

### Community 35 - "enquiries/tests/test_api_public.py"
Cohesion: 0.11
Nodes (7): VisitorEnquirySerializer, Meta, NoVisitorIdentityTests, PublicTestCase, SubmitTests, ThrottleTests, VisitorViewTests

### Community 37 - "common/validators.py"
Cohesion: 0.15
Nodes (9): combine_date_parts(), get_today(), validate_attachment(), validate_coded_phone_number(), validate_dob(), validate_future_datetime(), validate_is_future_datetime(), validate_otp() (+1 more)

### Community 38 - "training/api/v1/serializers.py"
Cohesion: 0.04
Nodes (26): AdminTrainingSerializer, Meta, FAQSerializer, Meta, FAQ, Meta, replace_faqs(), available_categories() (+18 more)

### Community 39 - "notify() service (notification.services.notify)"
Cohesion: 0.12
Nodes (22): Claim: qcluster is not needed for enquiries, users.services.admins_with_permission, control_panel app (admin API under admin/), users.services.create_admin, Event admin.account_created (note to change initial password), admin/institutes/{slug}/activity/ timeline, notification app (apps/notification), Notification email task (django-q2, one per row) (+14 more)

### Community 40 - ".url"
Cohesion: 0.16
Nodes (4): AccessTests, DetailTests, NoteTests, PortalTestCase

### Community 42 - "Location"
Cohesion: 0.29
Nodes (5): active_municipalities(), LocationLevel, MunicipalityType, Location, Meta

### Community 43 - "Category"
Cohesion: 0.08
Nodes (14): BaseModel, Meta, SlugModel, Meta, Category, Meta, _check_parent(), create_category() (+6 more)

### Community 44 - "CategoryConstraintTests"
Cohesion: 0.13
Nodes (3): CategoryConstraintTests, CategoryServiceTests, LoadCategoriesTests

### Community 46 - "settings/base.py"
Cohesion: 0.12
Nodes (3): Command, env_list(), load_jwt_key()

### Community 48 - "LoadLocationsTests"
Cohesion: 0.29
Nodes (3): level_counts(), load(), LoadLocationsTests

### Community 50 - "MemberRole"
Cohesion: 0.08
Nodes (15): AccessTests, IsolationTests, PeriodsTests, PortalTestCase, QueryCountTests, SummaryTests, TrainingTableTests, TrendTests (+7 more)

### Community 51 - "Notification"
Cohesion: 0.15
Nodes (8): NotificationSerializer, Meta, NotificationViewset, Notification, Meta, mark_all_read(), mark_read(), unread_count()

### Community 53 - "enquiries/api/v1/views.py"
Cohesion: 0.08
Nodes (12): PortalEnquiryFilter, Meta, EnquiryCreateSerializer, Meta, NepalMobileField, PortalEnquiryListSerializer, Meta, PortalEnquirySerializer (+4 more)

### Community 55 - "analytics/api/v1/views.py"
Cohesion: 0.14
Nodes (19): BreakdownQuerySerializer, BreakdownRowSerializer, BreakdownSerializer, PeriodOptionsSerializer, PeriodSerializer, PortalSummarySerializer, StatusShareSerializer, TrendBucketSerializer (+11 more)

### Community 56 - "AdminReportTestCase"
Cohesion: 0.09
Nodes (7): AccessTests, AdminReportTestCase, EnquiryListPeriodTests, InstituteTableTests, PeriodsTests, QueryCountTests, SummaryTests

### Community 57 - "validate_phone_number"
Cohesion: 0.29
Nodes (4): ValidatePanVatNumberTests, ValidatePhoneNumberTests, validate_pan_vat_number(), validate_phone_number()

### Community 61 - "Notification event registry (registry.EVENTS)"
Cohesion: 0.24
Nodes (11): Update 2026-11-20: enquiry events now notify institute staff, Institute staff audience (owner and staff, in-app and email), Event document.rejected, Event enquiry.converted (other staff only), Event enquiry.new (plain enquiry or interest), Events institute.approved/.rejected/.info_requested/.suspended/.reinstated, Events milestone.enquiries/.interest/.converted, Notification event registry (registry.EVENTS) (+3 more)

### Community 63 - "notify"
Cohesion: 0.18
Nodes (3): Event, notify(), NotifyTests

### Community 65 - "Enquiry model (apps/enquiries)"
Cohesion: 0.24
Nodes (14): Changing the status rules (change_status), EnquiryNote, Seat check on submit does not lock the training, Enquiry statuses, types and preferred time, enquiries.services.change_status, enquiries app, Enquiry model (apps/enquiries), Enquiry statuses (seven, any to any) (+6 more)

### Community 66 - "InstituteProfileSerializer"
Cohesion: 0.29
Nodes (3): InstituteProfileSerializer, Meta, ResubmitView

### Community 67 - "register"
Cohesion: 0.10
Nodes (10): register(), admins_with_permission(), consume_otp(), normalize_email(), _otp_keys(), send_otp(), send_password_reset_otp(), send_registration_otp() (+2 more)

### Community 70 - "notification/services.py"
Cohesion: 0.19
Nodes (5): Channel, send(), NotificationDedupe, Meta, send_notification_email()

### Community 72 - "training app"
Cohesion: 0.29
Nodes (10): registration_open_q change in training/services.py, expire_trainings daily job, Training.is_featured flag and set_featured, training.services.registration_open_q, training app, Training expiry: daily expire_trainings job sets EXPIRED after end_date, training.services approve / reject / request_changes, Training status workflow (DRAFT to EXPIRED) (+2 more)

### Community 74 - "purge_old"
Cohesion: 0.18
Nodes (4): Command, purge_old(), purge_notifications(), PurgeTests

### Community 76 - "PortalTestCase"
Cohesion: 0.15
Nodes (4): EndToEndTests, PermissionMatrixTests, PortalTestCase, ResubmitTests

### Community 83 - "analytics/selectors.py"
Cohesion: 0.21
Nodes (5): ReportPeriod, TrendInterval, buckets(), week_windows(), BucketTests

### Community 84 - "Enquiry"
Cohesion: 0.20
Nodes (7): EnquiryStatus, EnquiryType, PreferredTime, Enquiry, Meta, summary(), SeatRaceTests

### Community 85 - "ReportSelectorTests"
Cohesion: 0.16
Nodes (6): admin_summary(), breakdown(), enquiry_trend(), noon(), ReportSelectorTests, admin_counts()

### Community 87 - "create_admin"
Cohesion: 0.14
Nodes (3): create_admin(), AdminApiTests, UsersApiTestCase

### Community 89 - "InstituteSummaryView"
Cohesion: 0.18
Nodes (4): InstituteActionRequiredSerializer, InstituteSummarySerializer, InstituteActionRequiredView, InstituteSummaryView

### Community 91 - "PortalTrainingRowSerializer"
Cohesion: 0.13
Nodes (5): PortalTrainingRowSerializer, change_percent(), percent(), PercentTests, AdminInstituteConversionSerializer

### Community 95 - "InstituteReviewEventTests"
Cohesion: 0.20
Nodes (3): AdminAccountEventTests, InstituteReviewEventTests, TrainingReviewEventTests

### Community 96 - "period_range"
Cohesion: 0.20
Nodes (4): day_bounds(), period_range(), DayBoundsTests, PeriodRangeTests

### Community 103 - "users/api/v1/views.py"
Cohesion: 0.06
Nodes (17): IdentityScopedRateThrottle, ActionAPIView, RegisterSendOTPView, RegisterVerifyOTPView, LoginSerializer, ProfileSerializer, Meta, UpdateStatusSerializer (+9 more)

### Community 106 - "common/api/v1/views.py"
Cohesion: 0.12
Nodes (9): LocationFilter, Meta, LocationSerializer, Meta, build_category_tree(), build_tree(), CategoryTreeView, LocationTreeView (+1 more)

### Community 107 - "PublicInstituteViewSet"
Cohesion: 0.17
Nodes (6): membership_duration(), PublicInstituteDetailSerializer, Meta, PublicInstituteListSerializer, Meta, PublicInstituteViewSet

### Community 109 - "InstituteRegistrationSerializer"
Cohesion: 0.14
Nodes (5): LocationInputSerializer, InstituteRegistrationSerializer, Meta, VenueSerializer, OTPField

### Community 111 - "is_valid_key"
Cohesion: 0.29
Nodes (4): _cache_key(), forget_key(), is_valid_key(), parse_app_key()

### Community 113 - "8. Open questions"
Cohesion: 0.20
Nodes (12): 4.5 Questions still open (1, 8, 14), Availability: seats minus CONVERTED enquiries above zero, Auth: email + password, JWT RS256 via simplejwt, 8. Open questions, Open question 1: enquiry retention, Open question: how an admin's password is reset, Open question: PRD 'Instructor Name' search has no field, Open question: endpoint that consumes a verified password-reset code (+4 more)

### Community 114 - "PortalTrainingsView"
Cohesion: 0.18
Nodes (3): PortalTrainingsView, portal_summary(), training_table()

### Community 115 - "AdminSerializer"
Cohesion: 0.20
Nodes (3): AdminSerializer, Meta, AdminViewSet

### Community 123 - "TrainingHub Backend System Design (DRAFT v0.6)"
Cohesion: 0.14
Nodes (9): Audit trail gap (change_status takes by, TODO(audit)), TrainingHub Backend System Design (DRAFT v0.6), Django apps and their state (section 2), AuditLog (proposed, not built), Decision log (answered questions), Decisions made (section 1), Non-functional requirements (section 6), 3.8 Notifications (built) (+1 more)

### Community 124 - "InstituteCoverSerializer"
Cohesion: 0.25
Nodes (3): InstituteCoverSerializer, Meta, PortalCoverView

### Community 127 - "helpers.py"
Cohesion: 0.22
Nodes (5): get_upload_path(), get_uuid_filename(), nested_getattr(), set_instance_fields(), update_instance()

### Community 132 - "institute_experience"
Cohesion: 0.24
Nodes (3): InstituteExperienceTests, _duration(), institute_experience()

### Community 133 - "update_admin"
Cohesion: 0.31
Nodes (3): _set_permissions(), update_admin(), StatusApiTests

### Community 135 - "delete_training"
Cohesion: 0.25
Nodes (4): DeleteTrainingTests, delete_training(), registration_open_q(), 2.4 Changes outside the new app

## Ambiguous Edges - Review These
- `Decision: hybrid mode dropped (2026-10-13)` → `PRD training modes: Physical, Online, Hybrid`  [AMBIGUOUS]
  docs/Training for Merojob (PRD).md · relation: conceptually_related_to
- `PRD institute locations (several, one main office)` → `Training venue: exactly one TrainingLocation, independent of institute offices`  [AMBIGUOUS]
  docs/Training for Merojob (PRD).md · relation: conceptually_related_to
- `Admin enquiries monitor listed as not built` → `admin/enquiries/ read-only monitor`  [AMBIGUOUS]
  docs/enquiries-status.md · relation: conceptually_related_to
- `Claim: qcluster is not needed for enquiries` → `Notification email task (django-q2, one per row)`  [AMBIGUOUS]
  docs/enquiries-status.md · relation: conceptually_related_to

## Knowledge Gaps
- **23 isolated node(s):** `Dependency: Django 5.2.4`, `Dependency: django-q2 1.8.0`, `Dependency: django-redis 6.0.0`, `Dependency: djangorestframework 3.16.0`, `Dev extras: debug toolbar, django-extensions, ipdb, ipython, fabric3, pylint` (+18 more)
  These have ≤1 connection - possible missing edges or undocumented components. (Counts symbols only; 872 node(s) total have ≤1 connection when file, concept and rationale nodes are included.)
- **69 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `Training` connect `Training` to `.create`, `training/services.py`, `training/models.py`, `Institute`, `institutes/api/v1/views.py`, `TrainingConstraintTests`, `control_panel/api/v1/views.py`, `delete_training`, `TrainingTestCase`, `AdminInstitutesApiTests`, `FilterTests`, `AdminEnquiryTests`, `PublicTrainingViewSet`, `SubmitTests`, `institutes/tests/test_api_portal.py`, `enquiries/services.py`, `training/api/v1/serializers.py`, `Category`, `enquiries/api/v1/views.py`, `AdminTrainingsFeaturedAndReviewApiTests`, `EnquiryEventTests`, `EditTests`, `Enquiry`, `InstituteSummaryView`, `PortalTrainingSerializer`, `AdminTrainingViewSet`?**
  _High betweenness centrality (0.101) - this node is a cross-community bridge._
- **Are the 61 inferred relationships involving `Training` (e.g. with `AdminTrainingFilter` and `institute_activity()`) actually correct?**
  _`Training` has 61 INFERRED edges - model-reasoned connections that need verification._
- **What connects `Dependency: Django 5.2.4`, `Dependency: django-q2 1.8.0`, `Dependency: django-redis 6.0.0` to the rest of the system?**
  _23 weakly-connected nodes found - possible documentation gaps or missing edges._
- **Should `.create` be split into smaller, more focused modules?**
  _Cohesion score 0.0504828797190518 - nodes in this community are weakly interconnected._
- **Why does `Role` connect `institutes/tests/test_api_portal.py` to `.create`, `UserManager`, `Institute`, `institutes/api/v1/views.py`, `institutes/services.py`, `.png`, `control_panel/api/v1/views.py`, `InvitationTests`, `RegistrationApiTests`, `AdminEnquiryTests`, `HasPlatformPermission`, `.url`, `DocumentTests`, `Category`, `RegistrationTests`, `PublicInstituteApiTests`, `MemberRole`, `ContactTests`, `register`, `PortalTestCase`, `add_location`, `Enquiry`, `User`, `create_admin`, `InstituteAdminSiteTests`, `UserConstraintTests`, `AuthApiTests`, `AdminSerializer`?**
  _High betweenness centrality (0.076) - this node is a cross-community bridge._

### Low-confidence Hints
_AMBIGUOUS edges — the extractor was unsure. Verify before acting on these._

- **What is the exact relationship between `Decision: hybrid mode dropped (2026-10-13)` and `PRD training modes: Physical, Online, Hybrid`?**
  _Edge tagged AMBIGUOUS (relation: conceptually_related_to) - confidence is low._
- **What is the exact relationship between `PRD institute locations (several, one main office)` and `Training venue: exactly one TrainingLocation, independent of institute offices`?**
  _Edge tagged AMBIGUOUS (relation: conceptually_related_to) - confidence is low._