# Important Files — eunoia-video-production

_Generated: 2026-07-16 00:02 UTC_

## `package.json`

- **Size:** 1.3 KB
- **Lines:** 49

```json
{
  "name": "eunoia-media-os",
  "version": "0.2.0",
  "description": "Eunoia Media OS — video production management system",
  "private": true,
  "workspaces": [
    "apps/*"
  ],
  "engines": {
    "node": ">=20.0.0"
  },
  "scripts": {
    "dev": "npm --workspace apps/web run dev",
    "build": "npm run build:backend && npm run build:web",
    "build:backend": "tsc --project tsconfig.json",
    "build:web": "npm --workspace apps/web run build",
    "typecheck": "tsc --noEmit --project tsconfig.test.json",
    "test": "jest",
    "test:coverage": "jest --coverage",
    "test:watch": "jest --watch",
    "lint": "echo \"No root lint configured\""
  },
  "dependencies": {
    "@anthropic-ai/sdk": "^0.109.0",
    "@fastify/cors": "^11.2.0",
    "@supabase/supabase-js": "^2.50.0",
    "fastify": "^5.10.0",
    "next": "^15.5.20",
    "pino": "^9.6.0",
    "react": "^19.2.7",
    "react-dom": "^19.2.7",
    "rss-parser": "^3.13.0",
    "zod": "^3.24.0"
  },
  "devDependencies": {
    "@tailwindcss/postcss": "^4.3.2",
    "@types/jest": "^29.5.14",
    "@types/node": "^22.20.0",
    "@types/react": "^19.0.0",
    "@types/react-dom": "^19.0.0",
    "autoprefixer": "^10.5.2",
    "jest": "^29.7.0",
    "postcss": "^8.5.16",
    "tailwindcss": "^4.3.2",
    "ts-jest": "^29.3.0",
    "typescript": "^5.8.0"
  }
}

```

## `apps/web/package.json`

- **Size:** 0.3 KB
- **Lines:** 18

```json
{
  "name": "eunoia-web-demo",
  "private": true,
  "version": "0.1.0",
  "scripts": {
    "dev": "next dev --port 3001",
    "build": "next build",
    "start": "next start",
    "lint": "next lint"
  },
  "dependencies": {
    "clsx": "^2.1.1",
    "framer-motion": "^12.42.2",
    "lucide-react": "^1.23.0",
    "recharts": "^3.9.2"
  }
}

```

## `src/index.ts`

- **Size:** 0.3 KB
- **Lines:** 12

```ts
export * from './core';
export * from './ai';
export * from './campaign';
export * from './revenue';
export * from './creative';
export * from './execution';
export * from './media';
export * from './discovery';
export * from './plugins';
export { createApp } from './app';
export type { AppDependencies, AppServices } from './app';

```

## `src/ai/index.ts`

- **Size:** 1.2 KB
- **Lines:** 29

```ts
export * from './domain/types/TaskType';
export * from './domain/types/ProviderType';
export * from './domain/types/ProviderStatus';
export * from './domain/types/ProviderCapabilities';
export * from './domain/types/ProviderHealth';
export * from './domain/types/ProviderCost';
export * from './domain/types/ProviderLimits';
export * from './domain/models/AIRequest';
export * from './domain/models/AIResponse';
export * from './domain/models/AIUsage';
export * from './domain/errors/AIError';
export * from './application/IAIProvider';
export * from './application/CostEstimator';
export * from './application/AIService';
export * from './routing/RoutingStrategy';
export * from './routing/RoutingPolicy';
export * from './routing/AIRouter';
export * from './memory/IMemoryStore';
export * from './memory/InMemoryMemoryStore';
export * from './memory/ConversationMemory';
export * from './memory/AgentMemory';
export * from './prompts/PromptTemplate';
export * from './prompts/PromptRenderer';
export * from './prompts/PromptRegistry';
export * from './observability/RequestTrace';
export * from './infrastructure/providers/OpenAIProvider';
export * from './infrastructure/providers/ClaudeProvider';
export * from './infrastructure/providers/GeminiProvider';

```

## `src/campaign/index.ts`

- **Size:** 2.0 KB
- **Lines:** 59

```ts
// Domain — enumerations & entity
export {
  Campaign,
  CampaignType,
  CampaignStatus,
  CampaignPriority,
} from './domain/models/Campaign';
export type { CampaignProps, CreateCampaignProps } from './domain/models/Campaign';

// Domain — value objects
export { CampaignBudget } from './domain/models/CampaignBudget';
export type { CampaignBudgetProps } from './domain/models/CampaignBudget';

export { CampaignTarget } from './domain/models/CampaignTarget';
export type { CampaignTargetProps } from './domain/models/CampaignTarget';

export { CampaignMetrics } from './domain/models/CampaignMetrics';
export type { CampaignMetricsProps } from './domain/models/CampaignMetrics';

export { CampaignGoal, CampaignGoalType } from './domain/models/CampaignGoal';
export type { CampaignGoalProps } from './domain/models/CampaignGoal';

export { CampaignAudience } from './domain/models/CampaignAudience';
export type { CampaignAudienceProps, AgeRange } from './domain/models/CampaignAudience';

export { CampaignChannel } from './domain/models/CampaignChannel';
export type { CampaignChannelProps } from './domain/models/CampaignChannel';

export { CampaignLifecycle } from './domain/models/CampaignLifecycle';
export type { CampaignLifecycleProps } from './domain/models/CampaignLifecycle';

// Domain — repository contract
export type {
  ICampaignRepository,
  CampaignFilter,
  CampaignPatch,
} from './domain/repositories/ICampaignRepository';

// Domain events
export { CAMPAIGN_EVENT_TYPES } from './events/CampaignEvents';
export type {
  CampaignEventType,
  CampaignCreated,
  CampaignApproved,
  CampaignStarted,
  CampaignPaused,
  CampaignCompleted,
  CampaignCancelled,
  CampaignArchived,
  CampaignBudgetExceeded,
} from './events/CampaignEvents';

// Application — service
export { CampaignService } from './application/CampaignService';
export type { CreateCampaignInput } from './application/CampaignService';

// Infrastructure — repository
export { SupabaseCampaignRepository } from './infrastructure/SupabaseCampaignRepository';

```

## `src/core/index.ts`

- **Size:** 0.6 KB
- **Lines:** 16

```ts
export * from './config/AppConfig';
export * from './events/DomainEvent';
export * from './events/IEventBus';
export * from './events/InMemoryEventBus';
export * from './queue/types';
export * from './queue/JobQueue';
export * from './scheduler/ISchedulerService';
export * from './scheduler/SchedulerService';
export * from './metrics/IMetricsService';
export * from './metrics/MetricsService';
export * from './storage/IStorageProvider';
export * from './storage/LocalStorageProvider';
export * from './storage/GoogleDriveProvider';
export * from './engine/HealthService';
export * from './engine/Engine';

```

## `src/creative/index.ts`

- **Size:** 3.2 KB
- **Lines:** 78

```ts
// Types
export {
  CreativeGoal,
  Platform,
  CreativeStrategyType,
  ContentType,
  VideoLength,
  VIDEO_LENGTH_SECONDS,
  HookStrategy,
  StoryStructure,
  CTAStrategy,
  ThumbnailStyle,
  VoiceStyle,
  MusicMood,
  VisualStyle,
  CreativePlanStatus,
} from './domain/types';

// Domain Models
export { ContentBrief } from './domain/models/ContentBrief';
export type { ContentBriefProps } from './domain/models/ContentBrief';
export { CreativeStrategy } from './domain/models/CreativeStrategy';
export type { CreativeStrategyProps } from './domain/models/CreativeStrategy';
export { PromptPackage, makeLLMPrompt, makeImagePrompt, makeVideoPrompt, makeVoicePrompt, makeMusicPrompt } from './domain/models/PromptPackage';
export type { PromptPackageProps, LLMPrompt, ImagePrompt, VideoPrompt, VoicePrompt, MusicPrompt } from './domain/models/PromptPackage';
export { ScriptPlan } from './domain/models/ScriptPlan';
export type { ScriptPlanProps, SceneDescription } from './domain/models/ScriptPlan';
export { ThumbnailPlan } from './domain/models/ThumbnailPlan';
export type { ThumbnailPlanProps } from './domain/models/ThumbnailPlan';
export { VoicePlan } from './domain/models/VoicePlan';
export type { VoicePlanProps, VoicePacing } from './domain/models/VoicePlan';
export { MusicPlan } from './domain/models/MusicPlan';
export type { MusicPlanProps } from './domain/models/MusicPlan';
export { PlatformPlan } from './domain/models/PlatformPlan';
export type { PlatformPlanProps } from './domain/models/PlatformPlan';
export { ProductionPlan } from './domain/models/ProductionPlan';
export type { ProductionPlanProps } from './domain/models/ProductionPlan';
export { CreativePlan } from './domain/models/CreativePlan';
export type { CreativePlanProps, CreateCreativePlanProps } from './domain/models/CreativePlan';

// Repository
export type { ICreativeRepository, CreativeFilter, CreativePatch } from './domain/repositories/ICreativeRepository';

// Events
export { CREATIVE_EVENT_TYPES } from './events/CreativeEvents';
export type {
  CreativeEventType,
  CreativePlanGenerated,
  PromptPackageCreated,
  ProductionPlanCreated,
  CreativePlanApproved,
  CreativePlanRejected,
} from './events/CreativeEvents';

// Strategy
export { StrategySelector } from './strategy/StrategySelector';
export type { StrategyDecision } from './strategy/StrategySelector';

// Prompts
export { PromptBuilder } from './prompts/PromptBuilder';

// Planning
export { ProductionPlanner } from './planning/ProductionPlanner';

// Application
export { CreativeIntelligenceService } from './application/CreativeIntelligenceService';
export type { GenerateCreativePlanInput } from './application/CreativeIntelligenceService';

// Infrastructure
export { SupabaseCreativeRepository } from './infrastructure/SupabaseCreativeRepository';

// Extension Points
export type { IPromptOptimizer } from './extensions/IPromptOptimizer';
export type { IThumbnailOptimizer } from './extensions/IThumbnailOptimizer';
export type { IScriptOptimizer } from './extensions/IScriptOptimizer';
export type { ITrendOptimizer, TrendSignal } from './extensions/ITrendOptimizer';
export type { IBrandGuidelineProvider, BrandGuidelines } from './extensions/IBrandGuidelineProvider';

```

## `src/discovery/index.ts`

- **Size:** 2.4 KB
- **Lines:** 47

```ts
// Domain — models
export { Opportunity, OpportunityStatus } from './domain/models/Opportunity';
export type { OpportunityProps, CreateOpportunityProps } from './domain/models/Opportunity';
export { OpportunityScore } from './domain/models/OpportunityScore';
export type { OpportunityScoreProps } from './domain/models/OpportunityScore';

// Domain — provider contract
export { DiscoverySource } from './domain/providers/IDiscoveryProvider';
export type { FetchParams, RawOpportunity, IDiscoveryProvider } from './domain/providers/IDiscoveryProvider';

// Domain — repository contract
export type {
  IOpportunityRepository,
  OpportunityFilter,
  OpportunityPatch,
} from './domain/repositories/IOpportunityRepository';

// Domain — registry contract
export type { IProviderRegistry } from './domain/registry/IProviderRegistry';

// Application — scoring
export type { IOpportunityScoringService } from './application/scoring/IOpportunityScoringService';
export { OpportunityScoringService } from './application/scoring/OpportunityScoringService';

// Application — service
export { DiscoveryService } from './application/services/DiscoveryService';
export type { DiscoverParams } from './application/services/DiscoveryService';

// Infrastructure — providers
export { RssProvider } from './infrastructure/providers/RssProvider';
export type { RssProviderConfig } from './infrastructure/providers/RssProvider';
export { GoogleTrendsProvider } from './infrastructure/providers/GoogleTrendsProvider';
export type { GoogleTrendsProviderConfig } from './infrastructure/providers/GoogleTrendsProvider';
export { RedditProvider } from './infrastructure/providers/RedditProvider';
export type { RedditProviderConfig } from './infrastructure/providers/RedditProvider';
export { YouTubeProvider } from './infrastructure/providers/YouTubeProvider';
export type { YouTubeProviderConfig } from './infrastructure/providers/YouTubeProvider';
export { WhopProvider } from './infrastructure/providers/WhopProvider';
export type { WhopProviderConfig } from './infrastructure/providers/WhopProvider';

// Infrastructure — registry
export { ProviderRegistry } from './infrastructure/registry/ProviderRegistry';

// Infrastructure — repository
export { SupabaseOpportunityRepository } from './infrastructure/repositories/SupabaseOpportunityRepository';
export { InMemoryOpportunityRepository } from './infrastructure/repositories/InMemoryOpportunityRepository';

```

## `src/execution/index.ts`

- **Size:** 4.2 KB
- **Lines:** 80

```ts
// Domain Models
export { ExecutionStatus, TERMINAL_STATUSES } from './domain/models/ExecutionStatus';
export { NodeType } from './domain/models/NodeType';
export { ExecutionArtifact } from './domain/models/ExecutionArtifact';
export type { ExecutionArtifactProps, CreateExecutionArtifactProps } from './domain/models/ExecutionArtifact';
export { ExecutionResult } from './domain/models/ExecutionResult';
export type { ExecutionResultProps } from './domain/models/ExecutionResult';
export { ExecutionEdge } from './domain/models/ExecutionEdge';
export type { ExecutionEdgeProps, EdgeCondition } from './domain/models/ExecutionEdge';
export { ExecutionDependency } from './domain/models/ExecutionDependency';
export type { ExecutionDependencyProps } from './domain/models/ExecutionDependency';
export { ExecutionNode } from './domain/models/ExecutionNode';
export type { ExecutionNodeProps, CreateExecutionNodeProps } from './domain/models/ExecutionNode';
export { ExecutionCheckpoint } from './domain/models/ExecutionCheckpoint';
export type { ExecutionCheckpointProps, CreateExecutionCheckpointProps } from './domain/models/ExecutionCheckpoint';
export { ExecutionContext } from './domain/models/ExecutionContext';
export type { ExecutionContextProps } from './domain/models/ExecutionContext';
export { ExecutionGraph } from './domain/models/ExecutionGraph';
export type { ExecutionGraphProps, CreateExecutionGraphProps } from './domain/models/ExecutionGraph';
export { ExecutionPlan } from './domain/models/ExecutionPlan';
export type { ExecutionPlanProps, CreateExecutionPlanProps } from './domain/models/ExecutionPlan';

// Repository
export type { IExecutionRepository, ExecutionFilter } from './domain/repositories/IExecutionRepository';

// Events
export { EXECUTION_EVENT_TYPES } from './events/ExecutionEvents';
export type {
  ExecutionEventType,
  ExecutionStarted,
  ExecutionNodeStarted,
  ExecutionNodeCompleted,
  ExecutionNodeFailed,
  ExecutionPaused,
  ExecutionResumed,
  ExecutionCancelled,
  ExecutionFinished,
} from './events/ExecutionEvents';

// Adapter Interfaces
export type { IImageGenerator, ImageGenerationInput, ImageGenerationOutput } from './adapters/IImageGenerator';
export type { IVideoGenerator, VideoGenerationInput, VideoGenerationOutput } from './adapters/IVideoGenerator';
export type { IVoiceGenerator, VoiceGenerationInput, VoiceGenerationOutput } from './adapters/IVoiceGenerator';
export type { IMusicGenerator, MusicGenerationInput, MusicGenerationOutput } from './adapters/IMusicGenerator';
export type { IVideoAssembler, VideoAssemblyInput, VideoAssemblyOutput } from './adapters/IVideoAssembler';
export type { IUploader, UploadInput, UploadOutput } from './adapters/IUploader';
export type { IPublisher, PublishInput, PublishOutput } from './adapters/IPublisher';

// Mock Adapters
export { MockImageGenerator } from './adapters/mock/MockImageGenerator';
export { MockVideoGenerator } from './adapters/mock/MockVideoGenerator';
export { MockVoiceGenerator } from './adapters/mock/MockVoiceGenerator';
export { MockMusicGenerator } from './adapters/mock/MockMusicGenerator';
export { MockVideoAssembler } from './adapters/mock/MockVideoAssembler';
export { MockUploader } from './adapters/mock/MockUploader';
export { MockPublisher } from './adapters/mock/MockPublisher';

// Graph Engine
export { ExecutionGraphEngine } from './graph/ExecutionGraphEngine';
export type { GraphValidationResult } from './graph/ExecutionGraphEngine';

// Planning
export { ExecutionPlanner } from './planning/ExecutionPlanner';
export type { PlannerInput, PlannerOutput } from './planning/ExecutionPlanner';

// Validation
export { ExecutionValidator } from './validation/ExecutionValidator';
export type { ValidationError, ExecutionValidationResult } from './validation/ExecutionValidator';

// Orchestration
export { ExecutionEngine } from './orchestration/ExecutionEngine';
export type { ExecutionAdapters } from './orchestration/ExecutionEngine';

// Application
ex

… [truncated — full file is 80 lines]
```

## `src/media/index.ts`

- **Size:** 3.6 KB
- **Lines:** 74

```ts
// Domain Models
export { AssetSourceType } from './domain/models/AssetSourceType';
export { AssetStatus } from './domain/models/AssetStatus';
export { ProcessingJobType } from './domain/models/ProcessingJobType';
export type { VideoResolution } from './domain/models/VideoResolution';
export { meetsMinimumResolution } from './domain/models/VideoResolution';
export type { QualityWarningCode, QualityWarning } from './domain/models/QualityWarning';
export type { AssetTransformation } from './domain/models/AssetTransformation';
export { AssetLineage } from './domain/models/AssetLineage';
export type { AssetLineageProps, CreateAssetLineageProps } from './domain/models/AssetLineage';
export type { TitleCandidate } from './domain/models/TitleCandidate';
export type { Chapter } from './domain/models/Chapter';
export { ThumbnailCandidate } from './domain/models/ThumbnailCandidate';
export type { ThumbnailCandidateProps, CreateThumbnailCandidateProps } from './domain/models/ThumbnailCandidate';
export { VideoMetadataDraft } from './domain/models/VideoMetadataDraft';
export type { VideoMetadataDraftProps, CreateVideoMetadataDraftProps } from './domain/models/VideoMetadataDraft';
export { ProcessingJob } from './domain/models/ProcessingJob';
export type { ProcessingJobProps, CreateProcessingJobProps } from './domain/models/ProcessingJob';
export { VideoAsset } from './domain/models/VideoAsset';
export type { VideoAssetProps, CreateVideoAssetProps } from './domain/models/VideoAsset';

// Domain Repositories
export type { IVideoAssetRepository, VideoAssetFilter } from './domain/repositories/IVideoAssetRepository';
export type { IProcessingJobRepository } from './domain/repositories/IProcessingJobRepository';

// Adapter Interfaces
export type { IMediaValidator, ValidationResult } from './adapters/IMediaValidator';
export type { IAIMetadataExtractor, MetadataExtractionInput, MetadataExtractionResult } from './adapters/IAIMetadataExtractor';
export type { IThumbnailExtractor, ThumbnailExtractionInput, ThumbnailExtractionResult } from './adapters/IThumbnailExtractor';

// Mock Adapters
export { MockMediaValidator } from './adapters/mock/MockMediaValidator';
export { MockAIMetadataExtractor } from './adapters/mock/MockAIMetadataExtractor';
export { MockThumbnailExtractor } from './adapters/mock/MockThumbnailExtractor';

// Events
export { PIPELINE_EVENT_TYPES } from './events/PipelineEvents';
export type {
  PipelineEventType,
  AssetIngestedPayload,
  DuplicateDetectedPayload,
  ValidationFailedPayload,
  ProcessingStartedPayload,
  ProcessingCompletedPayload,
  ProcessingFailedPayload,
  MetadataReadyPayload,
  ThumbnailReadyPayload,
  MetadataAcceptedPayload,
  AssetIngested,
  DuplicateDetected,
  ValidationFailed,
  ProcessingStarted,
  ProcessingCompleted,
  ProcessingFailed,
  MetadataReady,
  ThumbnailReady,
  MetadataAccepted,
} from './events/PipelineEvents';

// Application Services
export { MediaIngestionService } from './application/MediaIngestionService';
export type { IngestInput, IngestResult } from './application/MediaIngestionService';
export { MediaProcessingService } from './application/MediaProcessingService';
export { MetadataAcceptanceService } from './application/MetadataAcceptanceService';
export type { MetadataAcceptanceInput } from './application/MetadataAcceptanceService';

// Workflow
export { IngestionPipeline } from './workflow/IngestionPipeline';
export type { IngestionPipelineInput, IngestionPipelineResult } from './workflow/IngestionPipeline';

// Infrastructure
export { InMemoryVideoAssetRepository } from './infrastructure/InMemoryVideoAssetRepository';
export { InMemoryProcessingJobRepository } from './infrastructure/InMemoryProcessingJobRepository';

```

## `src/plugins/index.ts`

- **Size:** 1.0 KB
- **Lines:** 23

```ts
export * from './contracts/ConfigField';
export * from './contracts/IPlugin';
export * from './contracts/PluginCapability';
export * from './contracts/PluginContext';
export * from './contracts/PluginDependency';
export * from './contracts/PluginHealth';
export * from './contracts/PluginManifest';
export * from './contracts/PluginMetadata';
export * from './contracts/PluginPermission';
export * from './contracts/PluginStatus';
export * from './core/errors/PluginError';
export * from './events/PluginEvents';
export * from './lifecycle/PluginLifecycleManager';
export * from './loader/DependencyResolver';
export * from './loader/ManifestValidator';
export * from './loader/PluginConfigValidator';
export * from './loader/PluginLoader';
export * from './marketplace/MarketplaceModels';
export * from './marketplace/MarketplaceService';
export * from './marketplace/InMemoryMarketplaceSource';
export * from './observability/PluginMetrics';
export * from './registry/PluginRegistry';

```

## `src/product/index.ts`

- **Size:** 1.2 KB
- **Lines:** 22

```ts
// Domain
export { WorkflowState } from './domain/WorkflowState';
export { WorkflowContext } from './domain/WorkflowContext';
export type { ProductWorkflowInput } from './domain/WorkflowContext';
export { WorkflowResult } from './domain/WorkflowResult';
export { WorkflowRun } from './domain/WorkflowRun';
export { ProductWorkflow, WORKFLOW_STAGES } from './domain/ProductWorkflow';

// Publishing
export { PublishingStatus } from './publishing/IPublishingGateway';
export type { PublishRequest, PublishResponse, IPublishingGateway } from './publishing/IPublishingGateway';
export { MockPublishingGateway } from './publishing/MockPublishingGateway';

// Application
export { WorkflowRunner } from './application/WorkflowRunner';
export { ProductionCoordinator } from './application/ProductionCoordinator';
export type { ProductionCoordinatorDependencies, ProductionResult } from './application/ProductionCoordinator';
export { WorkflowCoordinator } from './application/WorkflowCoordinator';
export type { WorkflowCoordinatorDependencies } from './application/WorkflowCoordinator';
export { ProductService } from './application/ProductService';
export type { RunProductWorkflowInput } from './application/ProductService';

```

## `src/revenue/index.ts`

- **Size:** 2.8 KB
- **Lines:** 63

```ts
// Domain Models
export { RevenuePrediction } from './domain/models/RevenuePrediction';
export type { RevenuePredictionProps } from './domain/models/RevenuePrediction';
export { RevenueModel } from './domain/models/RevenueModel';
export type { RevenueModelProps } from './domain/models/RevenueModel';
export { CostModel, CostCategory } from './domain/models/CostModel';
export type { CostModelProps } from './domain/models/CostModel';
export { RiskAssessment, RiskLevel, RiskFactor } from './domain/models/RiskAssessment';
export type { RiskAssessmentProps } from './domain/models/RiskAssessment';
export { CompetitionAssessment, CompetitionLevel } from './domain/models/CompetitionAssessment';
export type { CompetitionAssessmentProps } from './domain/models/CompetitionAssessment';
export { InvestmentScore, DecisionOutcome, SCORE_WEIGHTS } from './domain/models/InvestmentScore';
export type { InvestmentScoreProps } from './domain/models/InvestmentScore';
export {
  InvestmentDecision,
  DecisionSubjectType,
} from './domain/models/InvestmentDecision';
export type {
  InvestmentDecisionProps,
  CreateInvestmentDecisionProps,
} from './domain/models/InvestmentDecision';

// Repository
export type { IRevenueRepository, RevenueFilter } from './domain/repositories/IRevenueRepository';

// Events
export { REVENUE_EVENT_TYPES } from './events/RevenueEvents';
export type {
  RevenueEventType,
  RevenuePredicted,
  InvestmentApproved,
  InvestmentRejected,
  InvestmentRequiresReview,
} from './events/RevenueEvents';

// Scoring
export { RiskEvaluator } from './scoring/RiskEvaluator';
export type { RiskEvaluationInput } from './scoring/RiskEvaluator';
export { CompetitionEvaluator } from './scoring/CompetitionEvaluator';
export type { CompetitionEvaluationInput } from './scoring/CompetitionEvaluator';
export { InvestmentScorer } from './scoring/InvestmentScorer';
export type { ScoreInputs } from './scoring/InvestmentScorer';

// Prediction
export { RevenuePredictionEngine } from './prediction/RevenuePredictionEngine';

// Application
export { RevenueIntelligenceService } from './application/RevenueIntelligenceService';
export type {
  EvaluateCampaignInput,
  EvaluateOpportunityInput,
} from './application/RevenueIntelligenceService';

// Infrastructure
export { SupabaseRevenueRepository } from './infrastructure/SupabaseRevenueRepository';

// Extension Points
export type { IMLPredictionModel, PredictionInputs, HistoricalMetrics } from './extensions/IMLPredictionModel';
export type { IHistoricalAnalyticsProvider } from './extensions/IHistoricalAnalyticsProvider';
export type { ILLMReasoningEngine, ReasoningContext } from './extensions/ILLMReasoningEngine';
export type { IABTestingService, ABTestVariant, ABTestResult } from './extensions/IABTestingService';
export type { IReinforcementLearningAgent, StateVector } from './extensions/IReinforcementLearningAgent';

```

## `jest.config.js`

- **Size:** 0.4 KB
- **Lines:** 16

```js
/** @type {import('jest').Config} */
module.exports = {
  preset: 'ts-jest',
  testEnvironment: 'node',
  roots: ['<rootDir>/tests'],
  testMatch: ['**/*.test.ts'],
  transform: {
    '^.+\\.tsx?$': ['ts-jest', { tsconfig: 'tsconfig.test.json' }],
  },
  coverageDirectory: 'coverage',
  collectCoverageFrom: [
    'src/**/*.ts',
    '!src/**/index.ts',
  ],
};

```

## `tsconfig.json`

- **Size:** 0.7 KB
- **Lines:** 28

```json
{
  "compilerOptions": {
    "target": "ES2022",
    "module": "commonjs",
    "lib": ["ES2022"],
    "outDir": "dist",
    "rootDir": "src",
    "strict": true,
    "esModuleInterop": true,
    "skipLibCheck": true,
    "declaration": true,
    "declarationMap": true,
    "sourceMap": true,
    "resolveJsonModule": true,
    "forceConsistentCasingInFileNames": true,
    "noImplicitAny": true,
    "strictNullChecks": true,
    "strictFunctionTypes": true,
    "strictBindCallApply": true,
    "noImplicitReturns": true,
    "noFallthroughCasesInSwitch": true,
    "noUncheckedIndexedAccess": true,
    "exactOptionalPropertyTypes": true
  },
  "include": ["src/**/*"],
  "exclude": ["node_modules", "dist", "tests"]
}

```

## `apps/web/tsconfig.json`

- **Size:** 0.5 KB
- **Lines:** 26

```json
{
  "extends": "../../tsconfig.json",
  "compilerOptions": {
    "jsx": "preserve",
    "types": ["node"],
    "allowJs": true,
    "noEmit": true,
    "incremental": true,
    "moduleResolution": "node",
    "isolatedModules": true,
    "rootDir": "../..",
    "plugins": [
      {
        "name": "next"
      }
    ]
  },
  "exclude": ["node_modules"],
  "include": [
    "app/**/*",
    "demo-runtime/**/*",
    "../../src/**/*",
    ".next/types/**/*.ts"
  ]
}

```
