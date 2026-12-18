import { FormattedMessage } from '@umijs/max';
import { Tag } from 'antd';
import type { ProjectStatus } from '@/services/projects';

// 后端可能先于前端扩充字典。未知状态不能推断成已归档。
export default function ProjectStatusTag({
  status,
}: {
  status: ProjectStatus;
}) {
  return (
    <Tag color={status === 'active' ? 'success' : undefined}>
      {status === 'active' ? (
        <FormattedMessage id="projects.status.active" defaultMessage="运行中" />
      ) : status === 'archived' ? (
        <FormattedMessage
          id="projects.status.archived"
          defaultMessage="已归档"
        />
      ) : (
        <FormattedMessage
          id="projects.status.unknown"
          defaultMessage="暂时无法确认状态"
        />
      )}
    </Tag>
  );
}
