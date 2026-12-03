# Graph Report - traininghub-backend  (2026-12-03)

## Corpus Check
- 145 files · ~87,125 words
- Verdict: corpus is large enough that graph structure adds value.
- Unclassified: 3 file(s) not represented in the graph (top: (none) 3)

## Summary
- 2740 nodes · 6421 edges · 149 communities (86 shown, 63 thin omitted)
- Extraction: 87% EXTRACTED · 13% INFERRED · 0% AMBIGUOUS · INFERRED: 825 edges (avg confidence: 0.94)
- Token cost: 0 input · 0 output

## Graph Freshness
- Built from commit: `91c927ec`
- Run `git rev-parse HEAD` and compare to check if the graph is stale.
- Run `graphify update .` after code changes (no API cost).

## Community Hubs (Navigation)
- .create
- training/services.py
- training/models.py
- .beacon
- IsInstituteMember
- institutes/services.py
- .png
- control_panel/api/v1/serializers.py
- ActionAPIView
- InvitationTests
- RegistrationApiTests
- EditTests
- AdminTrainingViewSet
- viewsets.py
- AdminInstitutesApiTests
- FilterTests
- training app
- AdminReviewQueueTests
- PublicTrainingViewSet
- institutes app
- SubmitTests
- .as_
- RegistrationTests
- InstituteDocument
- Training
- institutes/tests/test_api_portal.py
- enquiries/services.py
- CappedLimitOffsetPaginationTests
- models/base.py
- EnquiryNote
- enquiries-status.md
- 8. Open questions
- OtpApiTests
- InstituteCategoriesTests
- AdminDocumentDownloadView
- SubmitTests
- AdminApiTests
- common/validators.py
- period_range
- notify() service (notification.services.notify)
- .url
- DocumentTests
- test_locations.py
- training/api/v1/serializers.py
- CategoryConstraintTests
- AdminApiTests
- django_core_exceptions
- AppKeyPermissionTests
- LocationModelTests
- PublicInstituteApiTests
- PortalTestCase
- Notification
- enquiries/api/v1/views.py
- institutes/api/v1/serializers.py
- analytics/api/v1/views.py
- AdminReportTestCase
- RegistrationOtpApiTests
- EnquiryConstraintTests
- PublicTrainingDetailSerializer
- AdminTrainingsFeaturedAndReviewApiTests
- Notification event registry (registry.EVENTS)
- EnquiryEventTests
- notify
- AdminCategoryApiTests
- Enquiry model (apps/enquiries)
- InstituteProfileSerializer
- users/services.py
- Category
- load_locations.py
- notification/services.py
- AdminInstituteViewSet
- TooManyRequests
- InvitationTests
- purge_old
- EnquiryCreateSerializer
- PortalTestCase
- InstituteTrainingModesTests
- ActionRequiredTests
- register
- LocationTests
- WorkflowTests
- NotificationApiTests
- analytics/selectors.py
- institutes/models.py
- ReportSelectorTests
- User
- EnforcedEndpointTests
- InstituteAdminSiteTests
- institutes/api/v1/views.py
- UserConstraintTests
- training_table
- app_key/tests.py
- AdminSerializer
- InstituteConstraintTests
- create_admin
- PortalGalleryViewSet
- users/api/v1/serializers.py
- AdminEnquiryFilter
- is_valid_key
- GalleryTests
- SocialLinkTests
- Enquiry
- HasPlatformPermission
- rest_framework_permissions
- LocationTests
- common/api/v1/views.py
- PortalTrainingSerializer
- AdminReportInstitutesView
- InstituteRegistrationSerializer
- NormalizedEmailSerializer
- AuthApiTests
- BreakdownTests
- BaseViewSet
- control_panel/api/v1/views.py
- FAQ
- BaseModel
- Dependency: Django 5.2.4
- Dependency: django-q2 1.8.0
- Dependency: django-redis 6.0.0
- Dependency: djangorestframework 3.16.0
- Dev extras: debug toolbar, django-extensions, ipdb, ipython, fabric3, pylint
- 4.3 Backend work not done
- InstituteCoverSerializer
- LocationApiTests
- notification/tasks.py
- helpers.py
- portal_summary
- InstituteDocumentSerializer
- DistributedKeyAuthentication
- TrainingConstraintTests
- AdminInstituteListSerializer
- UserManager
- AdminCategoryViewSet
- delete_training
- AppKeyModelTests
- enquiries/api/v1/serializers.py
- _count_of
- Location
- update_admin
- Command
- summary
- InstituteStatus
- apps_notification_init
- set_status
- record_view
- StableOrderingFilter
- expire_trainings.py

## God Nodes (most connected - your core abstractions)
1. `Training` - 100 edges
2. `Institute` - 72 edges
3. `InstituteStatus` - 70 edges
4. `TrainingStatus` - 66 edges
5. `Enquiry` - 62 edges
6. `AdminInstitutesApiTests` - 52 edges
7. `RegistrationApiTests` - 49 edges
8. `Role` - 48 edges
9. `DynamicFieldsModelSerializer` - 40 edges
10. `BaseModel` - 38 edges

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

## Communities (149 total, 63 thin omitted)

### Community 0 - ".create"
Cohesion: 0.05
Nodes (10): ActionQueryCountTests, AdminApiTests, CoverTests, LifecycleTests, PortalCreateTests, PortalEditTests, PortalPermissionTests, PortalTestCase (+2 more)

### Community 1 - "training/services.py"
Cohesion: 0.07
Nodes (41): TrainingReviewEventTests, TrainingStatus, LearningOutcome, Meta, TrainingContact, TrainingDetail, Meta, TrainingLocation (+33 more)

### Community 2 - "training/models.py"
Cohesion: 0.07
Nodes (16): duration_q(), prefix_query(), TrainingFilter, Meta, DurationBucket, DurationUnit, StartBucket, TrainingLevel (+8 more)

### Community 3 - ".beacon"
Cohesion: 0.09
Nodes (9): AccessTests, BeaconTestCase, ClientAddressTests, CountingTests, NoIdentityTests, ThrottleTests, ValidationTests, views_of() (+1 more)

### Community 4 - "IsInstituteMember"
Cohesion: 0.13
Nodes (8): PortalCEOView, PortalDocumentDownloadView, PortalDocumentViewSet, PortalInvitationViewSet, PortalSocialLinkViewSet, InstituteScopedMixin, IsInstituteMember, IsInstituteOwner

### Community 5 - "institutes/services.py"
Cohesion: 0.08
Nodes (32): PublicInstituteViewSet, Institute, Meta, InstituteCEO, InstituteGalleryImage, Meta, InstituteLocation, Meta (+24 more)

### Community 7 - "control_panel/api/v1/serializers.py"
Cohesion: 0.08
Nodes (21): AdminTrainingListSerializer, Meta, AdminTrainingSerializer, Meta, DashboardEnquiryCountsSerializer, DashboardInstituteCountsSerializer, DashboardTrainingCountsSerializer, ReviewQueueCountsSerializer (+13 more)

### Community 8 - "ActionAPIView"
Cohesion: 0.13
Nodes (6): IdentityScopedRateThrottle, ActionAPIView, RegisterSendOTPView, RegisterVerifyOTPView, SendOTPView, VerifyOTPView

### Community 10 - "RegistrationApiTests"
Cohesion: 0.09
Nodes (3): SeatRaceTests, convert(), RegistrationApiTests

### Community 11 - "EditTests"
Cohesion: 0.06
Nodes (7): CreateTests, EditTests, ExpiryTests, ReviewTests, SubmitTests, TrainingTestCase, TransitionTableTests

### Community 12 - "AdminTrainingViewSet"
Cohesion: 0.17
Nodes (5): AdminTrainingFilter, Meta, AdminTrainingFeaturedSerializer, ReasonSerializer, AdminTrainingViewSet

### Community 13 - "viewsets.py"
Cohesion: 0.17
Nodes (20): CreateListDestroyViewSet, CreateListRetrieveUpdateViewSet, CreateListUpdateDestroyViewSet, CreateListUpdateViewSet, CreateListViewSet, CreateRetrieveUpdateViewSet, CreateRetrieveViewSet, CreateUpdateViewSet (+12 more)

### Community 15 - "FilterTests"
Cohesion: 0.08
Nodes (9): DetailTests, FilterOptionTests, FilterTests, PublicTrainingTestCase, QueryCountTests, SearchTests, ShiftsAreShownTests, titles() (+1 more)

### Community 16 - "training app"
Cohesion: 0.09
Nodes (32): Category (two-level tree), common app (shared base classes and reference data), Core entities (section 3), expire_trainings daily job, Training.is_featured flag and set_featured, Institute model, Entity: InstituteCEO, Entity: InstituteContact (+24 more)

### Community 17 - "AdminReviewQueueTests"
Cohesion: 0.06
Nodes (4): AdminDashboardSummaryTests, AdminEnquiryTests, AdminReviewQueueTests, ControlPanelRoutesTests

### Community 18 - "PublicTrainingViewSet"
Cohesion: 0.10
Nodes (9): CoverSerializer, as_options(), PortalTrainingViewSet, PublicTrainingViewSet, transition(), run(), with_content(), annotate_institute_training_count() (+1 more)

### Community 19 - "institutes app"
Cohesion: 0.09
Nodes (32): consume_otp(), admin/enquiries/ read-only monitor, Admin audience (Super Admin plus holders of matching manage_* permission, in-app only), Event admin.document_reuploaded, Event admin.institute_verification, Event admin.training_review, admin/institutes/{slug}/activity/ timeline, InstituteDocument (with rejection reason) (+24 more)

### Community 20 - "SubmitTests"
Cohesion: 0.09
Nodes (6): ChangeStatusTests, NoteTests, ServiceTestCase, submit(), SubmitTests, SummaryTests

### Community 21 - ".as_"
Cohesion: 0.08
Nodes (4): CEOTests, ContactTests, ProfileTests, StaffTests

### Community 23 - "InstituteDocument"
Cohesion: 0.09
Nodes (16): AdminInstituteFilter, Meta, ChoiceInFilter, _document_items(), _institute_items(), pending_documents_count(), _reuploaded_documents(), review_queue() (+8 more)

### Community 24 - "Training"
Cohesion: 0.08
Nodes (15): _event(), institute_activity(), _live_trainings_in_category(), Training, Meta, annotate_institute_public_categories(), annotate_institute_public_counts(), annotate_institute_public_training_modes() (+7 more)

### Community 26 - "enquiries/services.py"
Cohesion: 0.15
Nodes (14): admin_counts(), _check_converted_milestone(), _check_intake_milestones(), _claim_phone_slot(), counts(), _fire_highest(), _is_open_duplicate(), _milestone_counts() (+6 more)

### Community 27 - "CappedLimitOffsetPaginationTests"
Cohesion: 0.17
Nodes (3): CappedLimitOffsetPagination, CappedLimitOffsetPaginationTests, limit_for()

### Community 28 - "models/base.py"
Cohesion: 0.21
Nodes (4): SlugModel, Meta, _slug_strip(), unique_slugify()

### Community 29 - "EnquiryNote"
Cohesion: 0.13
Nodes (11): EnquiryNoteSerializer, Meta, PortalEnquiryNoteView, EnquiryNote, Meta, add_note(), 2.1 Data (`apps/enquiries/models.py`), 2.2 Rules (`apps/enquiries/services.py`) (+3 more)

### Community 30 - "enquiries-status.md"
Cohesion: 0.11
Nodes (23): 1. In short, 3. Where the build differs from the prototype, 4.1 Before it works end to end, 4.2 Frontend changes against the prototype, 4.4 Risks and limits to know about, 4.5 Questions still open (numbers as in `docs/System Design.md`, section 8), 4. What needs changes, 5. How to check it (+15 more)

### Community 31 - "8. Open questions"
Cohesion: 0.10
Nodes (25): 4.5 Questions still open (1, 8, 14), Phase 2: Application (approve/reject/capacity) and learners, Availability: seats minus CONVERTED enquiries above zero, Categories: two-level tree with icon and hue, training uses a leaf, Auth: email + password, JWT RS256 via simplejwt, My enquiries: browser device token, last 90 days, 8. Open questions, Open question 1: enquiry retention (+17 more)

### Community 33 - "InstituteCategoriesTests"
Cohesion: 0.21
Nodes (4): entry(), InstituteCategoriesQueryTests, InstituteCategoriesTests, top_level()

### Community 35 - "SubmitTests"
Cohesion: 0.14
Nodes (4): NoVisitorIdentityTests, PublicTestCase, SubmitTests, ThrottleTests

### Community 37 - "common/validators.py"
Cohesion: 0.10
Nodes (13): ValidatePanVatNumberTests, ValidatePhoneNumberTests, combine_date_parts(), get_today(), validate_attachment(), validate_coded_phone_number(), validate_dob(), validate_future_datetime() (+5 more)

### Community 38 - "period_range"
Cohesion: 0.20
Nodes (4): day_bounds(), period_range(), DayBoundsTests, PeriodRangeTests

### Community 39 - "notify() service (notification.services.notify)"
Cohesion: 0.14
Nodes (18): Claim: qcluster is not needed for enquiries, users.services.admins_with_permission, control_panel app (admin API under admin/), users.services.create_admin, Event admin.account_created (note to change initial password), notification app (apps/notification), Notification email task (django-q2, one per row), Notifications inbox API (notifications/) (+10 more)

### Community 40 - ".url"
Cohesion: 0.08
Nodes (6): AccessTests, DetailTests, ListTests, NoteTests, PortalTestCase, StatusChangeTests

### Community 42 - "test_locations.py"
Cohesion: 0.29
Nodes (4): LocationLevel, MunicipalityType, clear_category_tree_cache(), clear_location_tree_cache()

### Community 43 - "training/api/v1/serializers.py"
Cohesion: 0.11
Nodes (5): active_municipalities(), LocationInputSerializer, DynamicFieldsSerializer, available_categories(), VenueSerializer

### Community 44 - "CategoryConstraintTests"
Cohesion: 0.13
Nodes (3): CategoryConstraintTests, CategoryServiceTests, LoadCategoriesTests

### Community 46 - "django_core_exceptions"
Cohesion: 0.10
Nodes (6): PrivateStorage, validate_document_file(), validate_image_file(), _validate_upload(), env_list(), load_jwt_key()

### Community 48 - "LocationModelTests"
Cohesion: 0.14
Nodes (4): level_counts(), load(), LoadLocationsTests, LocationModelTests

### Community 50 - "PortalTestCase"
Cohesion: 0.07
Nodes (8): AccessTests, IsolationTests, PeriodsTests, PortalTestCase, QueryCountTests, SummaryTests, TrainingTableTests, TrendTests

### Community 51 - "Notification"
Cohesion: 0.13
Nodes (8): NotificationSerializer, Meta, NotificationViewset, Notification, Meta, mark_all_read(), mark_read(), unread_count()

### Community 53 - "enquiries/api/v1/views.py"
Cohesion: 0.15
Nodes (7): PortalEnquiryFilter, Meta, PortalEnquiryListSerializer, Meta, PortalEnquirySerializer, Meta, PortalEnquiryViewSet

### Community 54 - "institutes/api/v1/serializers.py"
Cohesion: 0.09
Nodes (15): DynamicFieldsModelSerializer, AdminInstituteSerializer, Meta, EnquiryCountsSerializer, InstituteCEOSerializer, Meta, InstituteContactSerializer, Meta (+7 more)

### Community 55 - "analytics/api/v1/views.py"
Cohesion: 0.13
Nodes (21): BreakdownQuerySerializer, BreakdownRowSerializer, BreakdownSerializer, PeriodOptionsSerializer, PeriodSerializer, PortalSummarySerializer, StatusShareSerializer, TrainingViewSerializer (+13 more)

### Community 56 - "AdminReportTestCase"
Cohesion: 0.07
Nodes (8): AccessTests, AdminReportTestCase, EnquiryListPeriodTests, InstituteTableTests, PeriodsTests, QueryCountTests, SummaryTests, TrendTests

### Community 59 - "PublicTrainingDetailSerializer"
Cohesion: 0.11
Nodes (6): duration_text(), format_class_days(), PublicTrainingDetailSerializer, Meta, PublicTrainingListSerializer, Meta

### Community 61 - "Notification event registry (registry.EVENTS)"
Cohesion: 0.23
Nodes (12): Update 2026-11-20: enquiry events now notify institute staff, Institute staff audience (owner and staff, in-app and email), Event document.rejected, Event enquiry.converted (other staff only), Event enquiry.new (plain enquiry or interest), Events institute.approved/.rejected/.info_requested/.suspended/.reinstated, Events milestone.enquiries/.interest/.converted, Notification event registry (registry.EVENTS) (+4 more)

### Community 63 - "notify"
Cohesion: 0.18
Nodes (3): Event, notify(), NotifyTests

### Community 65 - "Enquiry model (apps/enquiries)"
Cohesion: 0.24
Nodes (14): Changing the status rules (change_status), EnquiryNote, Seat check on submit does not lock the training, Enquiry statuses, types and preferred time, enquiries.services.change_status, enquiries app, Enquiry model (apps/enquiries), Enquiry statuses (seven, any to any) (+6 more)

### Community 66 - "InstituteProfileSerializer"
Cohesion: 0.15
Nodes (5): InstituteProfileSerializer, Meta, InstituteProfileView, PortalContactView, ResubmitView

### Community 67 - "users/services.py"
Cohesion: 0.21
Nodes (8): OTPPurpose, get_otp(), send_otp_email(), send_password_reset_otp(), send_registration_otp_email(), _deliver_otp(), send_otp_email_task(), send_registration_otp_email_task()

### Community 68 - "Category"
Cohesion: 0.20
Nodes (7): Category, Meta, _check_parent(), create_category(), update_category(), AdminCategorySerializer, Meta

### Community 70 - "notification/services.py"
Cohesion: 0.20
Nodes (5): Channel, NotificationDedupe, Meta, claim(), mark_seen()

### Community 72 - "TooManyRequests"
Cohesion: 0.16
Nodes (3): TooManyRequests, RegistrationOtpServiceTests, api_exception_handler()

### Community 75 - "EnquiryCreateSerializer"
Cohesion: 0.14
Nodes (6): EnquiryCreateSerializer, Meta, VisitorEnquirySerializer, Meta, EnquiryCreateView, VisitorViewTests

### Community 76 - "PortalTestCase"
Cohesion: 0.10
Nodes (5): EndToEndTests, PermissionMatrixTests, PortalTestCase, ResubmitTests, SummaryTests

### Community 79 - "register"
Cohesion: 0.18
Nodes (6): register(), admins_with_permission(), normalize_email(), _otp_keys(), send_otp(), send_registration_otp()

### Community 83 - "analytics/selectors.py"
Cohesion: 0.18
Nodes (7): ReportPeriod, TrendInterval, TrainingViewDaily, Meta, buckets(), week_windows(), BucketTests

### Community 84 - "institutes/models.py"
Cohesion: 0.17
Nodes (12): _owner_prefetch(), InstituteType, InvitationStatus, MemberRole, InstituteInvitation, Meta, InstituteMember, Meta (+4 more)

### Community 85 - "ReportSelectorTests"
Cohesion: 0.19
Nodes (5): admin_summary(), breakdown(), enquiry_trend(), noon(), ReportSelectorTests

### Community 89 - "institutes/api/v1/views.py"
Cohesion: 0.08
Nodes (9): AcceptInvitationSerializer, InstituteActionRequiredSerializer, InstituteSummarySerializer, InvitationSerializer, Meta, AcceptInvitationView, InstituteActionRequiredView, InstituteSummaryView (+1 more)

### Community 91 - "training_table"
Cohesion: 0.12
Nodes (7): PortalTrainingRowSerializer, PortalTrainingsView, _per_training(), training_table(), change_percent(), percent(), PercentTests

### Community 93 - "AdminSerializer"
Cohesion: 0.20
Nodes (3): AdminSerializer, Meta, AdminViewSet

### Community 96 - "PortalGalleryViewSet"
Cohesion: 0.24
Nodes (5): GalleryImageSerializer, Meta, GalleryReorderSerializer, PortalGalleryViewSet, PortalLocationViewSet

### Community 97 - "users/api/v1/serializers.py"
Cohesion: 0.07
Nodes (13): LoginSerializer, PasswordChangeSerializer, ProfileSerializer, Meta, SendOTPSerializer, UpdateStatusSerializer, Meta, LoginView (+5 more)

### Community 98 - "AdminEnquiryFilter"
Cohesion: 0.17
Nodes (5): AdminEnquiryFilter, Meta, AdminEnquiryListSerializer, Meta, AdminEnquiryViewSet

### Community 99 - "is_valid_key"
Cohesion: 0.20
Nodes (5): _cache_key(), forget_key(), is_valid_key(), parse_app_key(), forget_deleted_key()

### Community 102 - "Enquiry"
Cohesion: 0.30
Nodes (5): EnquiryStatus, EnquiryType, PreferredTime, Enquiry, Meta

### Community 103 - "HasPlatformPermission"
Cohesion: 0.16
Nodes (7): AdminDocumentSerializer, Meta, AdminDocumentView, HasAnyPlatformPermission, HasPlatformPermission, IsInstituteStaff, IsPlatformAdmin

### Community 106 - "common/api/v1/views.py"
Cohesion: 0.21
Nodes (4): build_category_tree(), build_tree(), CategoryTreeView, LocationTreeView

### Community 108 - "AdminReportInstitutesView"
Cohesion: 0.22
Nodes (3): institute_conversion(), AdminInstituteConversionSerializer, AdminReportInstitutesView

### Community 109 - "InstituteRegistrationSerializer"
Cohesion: 0.14
Nodes (4): InstituteRegistrationSerializer, Meta, OTPField, UserRegistrationSerializer

### Community 110 - "NormalizedEmailSerializer"
Cohesion: 0.12
Nodes (6): NormalizedEmailSerializer, RegistrationOTPSerializer, RegistrationOTPVerifySerializer, VerifyOTPSerializer, verify_otp(), verify_registration_otp()

### Community 114 - "control_panel/api/v1/views.py"
Cohesion: 0.12
Nodes (13): AdminDashboardSummarySerializer, AdminReportSummarySerializer, AdminReviewQueueSerializer, DocumentReviewSerializer, ReviewQueueQuerySerializer, AdminDashboardSummaryView, AdminReportBreakdownView, AdminReportPeriodsView (+5 more)

### Community 115 - "FAQ"
Cohesion: 0.28
Nodes (3): FAQ, Meta, replace_faqs()

### Community 116 - "BaseModel"
Cohesion: 0.22
Nodes (5): BaseModel, Meta, InstituteContact, InstituteStatusLog, Meta

### Community 123 - "4.3 Backend work not done"
Cohesion: 0.11
Nodes (14): 4.3 Backend work not done, Admin enquiries monitor listed as not built, Audit trail gap (change_status takes by, TODO(audit)), Dashboard analytics gap (needs analytics app and view counting), Seats left and availability filter gap, TrainingHub Backend System Design (DRAFT v0.6), admin/dashboard/summary/ endpoint, analytics app (planned) (+6 more)

### Community 124 - "InstituteCoverSerializer"
Cohesion: 0.25
Nodes (3): InstituteCoverSerializer, Meta, PortalCoverView

### Community 126 - "notification/tasks.py"
Cohesion: 0.25
Nodes (3): send(), purge_notifications(), send_notification_email()

### Community 127 - "helpers.py"
Cohesion: 0.08
Nodes (13): InstituteExperienceTests, _duration(), get_upload_path(), get_uuid_filename(), institute_experience(), membership_duration(), nested_getattr(), set_instance_fields() (+5 more)

### Community 134 - "AdminCategoryViewSet"
Cohesion: 0.38
Nodes (3): AdminCategoryFilter, Meta, AdminCategoryViewSet

### Community 135 - "delete_training"
Cohesion: 0.25
Nodes (4): DeleteTrainingTests, delete_training(), registration_open_q(), 2.4 Changes outside the new app

### Community 138 - "_count_of"
Cohesion: 0.33
Nodes (3): _count_of(), _enquiries_in_category(), _enquiries_of_training()

### Community 139 - "Location"
Cohesion: 0.18
Nodes (7): LocationFilter, Meta, LocationSerializer, Meta, LocationViewSet, Location, Meta

### Community 140 - "update_admin"
Cohesion: 0.31
Nodes (3): _set_permissions(), update_admin(), StatusApiTests

### Community 143 - "InstituteStatus"
Cohesion: 0.12
Nodes (13): InstituteStatus, admin_counts(), approve(), _notify_status_change(), _ready_for_approval(), reinstate(), reject(), request_info() (+5 more)

### Community 145 - "set_status"
Cohesion: 0.50
Nodes (3): change_password(), _revoke_refresh_tokens(), set_status()

## Ambiguous Edges - Review These
- `Decision: hybrid mode dropped (2026-10-13)` → `PRD training modes: Physical, Online, Hybrid`  [AMBIGUOUS]
  docs/Training for Merojob (PRD).md · relation: conceptually_related_to
- `PRD institute locations (several, one main office)` → `Training venue: exactly one TrainingLocation, independent of institute offices`  [AMBIGUOUS]
  docs/Training for Merojob (PRD).md · relation: conceptually_related_to
- `admin/enquiries/ read-only monitor` → `Admin enquiries monitor listed as not built`  [AMBIGUOUS]
  docs/enquiries-status.md · relation: conceptually_related_to
- `Claim: qcluster is not needed for enquiries` → `Notification email task (django-q2, one per row)`  [AMBIGUOUS]
  docs/enquiries-status.md · relation: conceptually_related_to

## Knowledge Gaps
- **23 isolated node(s):** `Search: PostgreSQL full-text, simple config, word-prefix match`, `Dependency: djangorestframework-simplejwt 5.5.1 (with PyJWT crypto)`, `Dependency: Django 5.2.4`, `Dependency: django-q2 1.8.0`, `Dependency: django-redis 6.0.0` (+18 more)
  These have ≤1 connection - possible missing edges or undocumented components. (Counts symbols only; 901 node(s) total have ≤1 connection when file, concept and rationale nodes are included.)
- **63 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `Training` connect `Training` to `.create`, `training/services.py`, `training/models.py`, `TrainingConstraintTests`, `institutes/services.py`, `control_panel/api/v1/serializers.py`, `delete_training`, `enquiries/api/v1/serializers.py`, `EditTests`, `AdminTrainingViewSet`, `AdminInstitutesApiTests`, `FilterTests`, `AdminReviewQueueTests`, `PublicTrainingViewSet`, `SubmitTests`, `InstituteDocument`, `institutes/tests/test_api_portal.py`, `enquiries/services.py`, `models/base.py`, `training/api/v1/serializers.py`, `analytics/api/v1/views.py`, `PublicTrainingDetailSerializer`, `AdminTrainingsFeaturedAndReviewApiTests`, `EnquiryEventTests`, `Category`, `AdminInstituteViewSet`, `EnquiryCreateSerializer`, `analytics/selectors.py`, `institutes/models.py`, `institutes/api/v1/views.py`, `training_table`, `Enquiry`, `PortalTrainingSerializer`, `control_panel/api/v1/views.py`, `FAQ`, `BaseModel`?**
  _High betweenness centrality (0.108) - this node is a cross-community bridge._
- **Are the 67 inferred relationships involving `Training` (e.g. with `TrainingViewSerializer` and `TrainingViewDaily`) actually correct?**
  _`Training` has 67 INFERRED edges - model-reasoned connections that need verification._
- **What connects `Search: PostgreSQL full-text, simple config, word-prefix match`, `Dependency: djangorestframework-simplejwt 5.5.1 (with PyJWT crypto)`, `Dependency: Django 5.2.4` to the rest of the system?**
  _23 weakly-connected nodes found - possible documentation gaps or missing edges._
- **Should `.create` be split into smaller, more focused modules?**
  _Cohesion score 0.0504828797190518 - nodes in this community are weakly interconnected._
- **Why does `Enquiry` connect `Enquiry` to `institutes/services.py`, `control_panel/api/v1/serializers.py`, `enquiries/api/v1/serializers.py`, `_count_of`, `RegistrationApiTests`, `AdminReviewQueueTests`, `SubmitTests`, `InstituteDocument`, `Training`, `institutes/tests/test_api_portal.py`, `enquiries/services.py`, `EnquiryNote`, `SubmitTests`, `.url`, `enquiries/api/v1/views.py`, `analytics/api/v1/views.py`, `EnquiryConstraintTests`, `EnquiryEventTests`, `EnquiryCreateSerializer`, `analytics/selectors.py`, `institutes/models.py`, `ReportSelectorTests`, `institutes/api/v1/views.py`, `training_table`, `AdminEnquiryFilter`, `control_panel/api/v1/views.py`, `BaseModel`?**
  _High betweenness centrality (0.075) - this node is a cross-community bridge._

### Low-confidence Hints
_AMBIGUOUS edges — the extractor was unsure. Verify before acting on these._

- **What is the exact relationship between `Decision: hybrid mode dropped (2026-10-13)` and `PRD training modes: Physical, Online, Hybrid`?**
  _Edge tagged AMBIGUOUS (relation: conceptually_related_to) - confidence is low._
- **What is the exact relationship between `PRD institute locations (several, one main office)` and `Training venue: exactly one TrainingLocation, independent of institute offices`?**
  _Edge tagged AMBIGUOUS (relation: conceptually_related_to) - confidence is low._